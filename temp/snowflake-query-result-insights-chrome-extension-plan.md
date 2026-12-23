# 用 Chrome Extension 为 Snowflake Snowsight 增加 Query Result Insights：实施计划

> 更新日期：2026-12-23  
> 状态：实施计划，尚未开始编码  
> 目标：在不使用 Snowflake Cortex / CoCo 的前提下，通过现有 Chrome Extension 和本机 Agent，为 Snowsight 查询结果提供一键数据解读。

## 1. 目标与范围

截图中的体验包含两个相邻入口：结果表工具栏上的 **Quick insights**，以及右侧 CoCo 对话面板。用户希望保留“刚执行完 SQL，不复制数据、不切换工具，就能快速知道结果有什么值得注意”的操作方式，但把分析能力交给自己的 Chrome Extension 和 AI Provider。

本计划实现的是 **Query Result Insights**：围绕当前成功执行的 SQL 结果集，识别数据分布、异常、趋势、质量问题和值得继续调查的方向，并允许用户围绕本次结果追问。

不要将它与 Snowflake 官方的 **Query Insights** 混为一谈。后者位于 Query History 的 Query Profile 中，检查影响 SQL 执行性能的条件，例如扫描、Spill、Warehouse 排队和 Optima 优化；本计划分析的是查询返回的数据内容，不是执行计划。

MVP 不替代 Snowflake Worksheet、Chart、Pivot 或 Query Profile，也不尝试重建 CoCo 的通用 Agent 能力。只完成一个窄而完整的闭环：

1. 用户在 Snowsight 执行 SQL。
2. 用户点击 Extension 的 Insight 入口。
3. Extension 捕获当前结果表及有限的查询上下文。
4. 本机 Express API 执行确定性统计分析。
5. 现有 AI Provider 根据统计证据生成简短解释。
6. Extension 在侧边栏展示结果，并允许围绕本次分析继续提问。

### 已确认的产品依据

- Snowflake 的 CoCo VS Code Extension 文档明确描述了成功查询结果上的 Analyze 操作：它能把已经执行的结果网格直接作为对话上下文，无需用户复制行。这证明“结果网格作为分析上下文”是合理的产品交互模式，但该文档描述的是 VS Code Extension，不能据此推断 Snowsight 提供了可供第三方 Extension 使用的公开结果 API。
- Snowsight Worksheet 本身支持选择列、单元格、行和区域，提供自动上下文统计，并支持 Chart。官方文档说明这些自动统计可用于最多 100 万行的查询结果；结果还可以下载为 CSV 或 TSV。
- 这意味着 Extension 的增量价值不应只是重复显示 Min、Max、Count，而应该把列统计、跨列关系、异常检测和用户问题组织成有证据的分析说明。

## 2. 架构决策

| 决策 | 采用方案 | 原因 |
|---|---|---|
| 浏览器接入 | 复用现有 Chrome Extension | 已具备 chrome.scripting、chrome.debugger，不另建浏览器自动化客户端 |
| 本机通讯 | 复用现有 Express.js loopback API | 当前 Extension 与 Node.js Agent 已通过该通道通讯，没有迁移 Native Messaging 的必要 |
| 结果提取 | 首选 chrome.scripting 读取当前结果网格 DOM | 不需要访问 Snowflake 内部 API 或浏览器认证材料 |
| CDP | 仅作为 DOM 读取的受控后备路径 | chrome.debugger 权限较大，并且 attach 时有 Chrome 可见提示；不应把它变成任意 CDP 通道 |
| 统计 | Node.js/TypeScript 本地确定性分析 | 数字由程序计算，LLM 不负责计算事实 |
| 自然语言 | 使用项目现有 AI Provider 配置 | 不绑定 Snowflake Cortex，也不在 Extension 中放模型密钥 |
| 状态保存 | 默认只保存本机短期分析上下文 | 避免把查询结果永久写入日志或数据库 |
| 查询执行 | 不自动执行 SQL | Insight 是只读分析；后续 SQL 只能作为建议，由用户审阅后自行执行 |

整体上沿用仓库已有的 [不解密浏览器 Cookie 的本机 Agent 设计](./不解密浏览器Cookie的本机Agent设计.md)。本任务只需要增加一个专门的结果捕获和分析能力，不需要改变浏览器认证架构。

## 3. 结果捕获：先解决完整性，再谈 AI

这一层决定了后续分析是否可信。Snowsight 的结果表可能存在虚拟滚动、横向滚动、分页或只渲染当前视口的情况。不能因为页面上显示了 100 rows 就假设 Extension 已经拿到了完整查询结果，也不能把当前 DOM 中的几十行当成完整数据集。

### 3.1 Capture Adapter

新增一个独立的 Snowsight Result Capture Adapter，职责仅限于识别并读取当前活动 Worksheet 的成功结果集。

优先使用 chrome.scripting.executeScript，在当前用户授权的 Snowsight Tab 中读取：

- 当前结果区域及其可访问的表格语义；
- 列标题、列顺序和可读取的数据类型提示；
- 当前已经渲染的行和单元格；
- 用户选择的行、列或单元格范围（页面能可靠识别时）；
- 查询成功/失败状态；
- 页面明确展示的总行数、执行耗时、Query ID 等元数据（只在 UI 中确实可读时获取）；
- 当前 SQL 文本（仅在当前 Worksheet 中能明确定位时获取，且允许用户关闭此项）。

不要依赖未经确认的 React/Vue 内部 Store、压缩后的内部状态字段或 Snowflake 私有 REST Endpoint。DOM 选择器应集中在 Adapter 内，基于可访问名称、ARIA 角色和结果区域结构定位，避免在业务逻辑中散落大量 CSS Selector。Adapter 应保留少量 DOM Fixture，便于 Snowsight UI 更新后回归。

chrome.debugger 只在 scripting 无法可靠读取结果网格时作为后备方案，例如通过受控的 CDP DOM 能力读取页面结构。使用后立即 detach。不要启用 Network 拦截来读取 Snowsight 内部结果接口，也不要把 Runtime.evaluate 做成模型可调用的任意 JavaScript Tool。

### 3.2 结果完整性状态

每次捕获都必须带有明确的完整性标记：

| 状态 | 含义 | Insight 的表述规则 |
|---|---|---|
| complete | 已证明捕获了结果集的全部行 | 可以描述为“本次结果集” |
| viewport | 只捕获当前可见区域 | 必须写明“当前视口中的 N 行” |
| partial | 捕获了部分已加载行，或达到本地数据上限 | 所有统计结果都标记为样本结果 |
| unknown | 无法确认 DOM 中的行是否完整 | 不得声称结论覆盖完整结果集 |

同时记录 capturedRowCount、页面能可靠读取时的 reportedRowCount、captureMode、capturedAt 和被排除的数据范围。若捕获状态不确定，宁可展示“当前捕获了 100 行，完整性未知”，也不要悄悄将其说成全部查询数据。

建议保留两种分析入口：

**快速分析**：直接分析当前结果网格中已加载的行。它对应截图中一键查看结果的体验，适合几十到几百行的小结果集。侧边栏需要始终显示数据覆盖范围。

**完整结果分析**：当用户需要完整数据集时，使用 Snowsight 自己的 Download results 导出 CSV/TSV，再由 Extension 的文件导入入口读取。此路径不需要复制 Snowsight 的下载接口，也不需要获取 Snowflake 凭据。官方文档确认 Snowsight 支持 CSV/TSV 结果下载；导出文件的大小取决于结果规模。

不应在 MVP 中尝试自动模拟隐藏下载请求。未来若确实需要无文件导入的完整数据接入，再单独评估 Snowflake 官方 SQL API + 显式 OAuth 授权；这会引入独立身份认证、角色和权限范围，不属于本次最小实现。

## 4. 数据合同与 Express API

Extension 负责页面捕获和用户交互，不负责统计计算或模型调用。数据经过 Service Worker 校验后，发送给本机 Express API。沿用现有 API 的配对 Token、Origin 校验、请求大小限制和审计约定。

建议新增：

- POST /api/insights/analyze：提交结果上下文，运行统计分析并生成 Insight。
- POST /api/insights/:analysisId/follow-up：在已有分析上下文上追问。
- DELETE /api/insights/:analysisId：清除短期分析上下文。

第一版可以同步处理小数据集；超过请求大小或计算阈值时再转为任务式执行，不需要一开始引入 WebSocket。

建议的请求结构：

~~~json
{
  "schemaVersion": 1,
  "source": {
    "product": "snowflake-snowsight",
    "origin": "https://<account-host>",
    "capturedAt": "2026-12-23T10:00:00Z"
  },
  "query": {
    "queryId": "<optional-query-id>",
    "sql": "<optional-user-visible-sql>",
    "durationMs": 871
  },
  "result": {
    "captureMode": "dom-visible",
    "completeness": "viewport",
    "capturedRowCount": 100,
    "reportedRowCount": null,
    "columns": [
      { "name": "BASE_CURRENCY_ID", "typeHint": "string" },
      { "name": "QUOTE_CURRENCY_ID", "typeHint": "string" }
    ],
    "rows": [],
    "selectedRange": null
  },
  "options": {
    "includeSql": false,
    "includeCellValuesInModelContext": false
  }
}
~~~

上面的结构只用于说明合同；生产实现需要为 origin、字段长度、行列数和数据体积增加 Schema 校验。SQL、Query ID 和原始单元格值均为可选上下文，不应默认全部传入模型。

建议的响应结构：

~~~json
{
  "analysisId": "local-generated-id",
  "coverage": {
    "completeness": "viewport",
    "capturedRowCount": 100
  },
  "profile": {
    "rowCount": 100,
    "columnCount": 8,
    "columns": []
  },
  "insights": [
    {
      "id": "insight-1",
      "type": "distribution",
      "severity": "info",
      "summary": "某列的取值集中在少数类别",
      "evidenceRefs": ["column-3.top-values"],
      "caveat": "仅针对当前捕获的数据行"
    }
  ],
  "suggestedQuestions": []
}
~~~

evidenceRefs 必须指向统计引擎真实生成的结果，不能允许 LLM 任意创造数字。分析对象默认只存在于本机的短期内存上下文中，并设置过期和用户清除机制。审计日志只保存请求 ID、来源域名、捕获状态、分析状态、Provider 名称和耗时，不保存原始行数据、SQL 全文或敏感单元格值。

## 5. 确定性分析引擎

在 Node.js 侧增加独立的 query-insights 模块。它不依赖 Snowflake，也不直接调用 LLM。输入为标准化列和行，输出为可测试的统计 Profile 与 Insight Evidence。

### 5.1 列级 Profile

先做类型识别，并保留识别置信度。数值列、日期列、布尔列和类别列分别计算统计量；数字形式的 ID、代码和编号不能仅因为能转换成数字就被当成连续数值变量。

| 数据类型 | 统计内容 |
|---|---|
| 全部列 | 非空数、空值数、空值率、不同值数、唯一值比例、类型识别置信度 |
| 数值列 | Min、Max、Mean、Median、标准差、分位数、零值/负值比例、Top/Bottom 值 |
| 类别列 | Top N 类别及频次、长尾比例、高频类别集中度、唯一值比例 |
| 日期/时间列 | 最早/最晚时间、时间跨度、频率分布、缺失时间区间 |
| 全行 | 重复行数量、恒定列、疑似候选键和明显的数据格式问题 |

涉及金额、汇率、余额等十进制数时，不能直接用 JavaScript number 作为精确财务计算的唯一表示。保留原始字符串，并在聚合时使用项目已有的 Decimal 能力；只有在确认没有可复用实现时才增加小型十进制计算依赖。相关系数等统计量可以使用浮点计算，但要保留样本数和计算口径。

### 5.2 跨列与异常分析

在列级 Profile 之上做少量有明确证据的交叉分析：

- 数值列之间计算 Pearson / Spearman 相关性；样本数不足、缺失值过多或列值近似恒定时不生成结论。
- 类别列与数值列可以计算分组统计，显示各组的样本量、均值或中位数差异。
- 使用 IQR 或 MAD 识别统计离群点。离群点只表示“与当前分布不同”，不能直接称为错误或异常业务事件。
- 对日期列检查缺失区间、频率变化和明显的时间分布突变。
- 对重复值、空值、数据格式不一致和候选键冲突给出可复核的证据。

分析结果必须区分“观察到的事实”和“解释”。例如，“A 类占 82%”是统计事实；“业务过度依赖 A 类”则是需要业务背景才能成立的判断。相关性不能写成因果关系。对 viewport、partial 或 unknown 数据，只能给出带有覆盖范围限定的观察。

### 5.3 针对截图中 FX 数据的扩展

截图中的列名包含 BASE_CURRENCY_ID 和 QUOTE_CURRENCY，说明结果可能涉及货币对数据。通用分析引擎不应硬编码金融语义，但可以在核心稳定后加一个可选的 FX Profile：

- 识别 Base / Quote Currency 字段及汇率数值字段；
- 检查同一货币对重复记录、反向货币对是否存在以及时间戳是否可比；
- 只有在汇率方向、时间戳和报价口径都明确时，才检查正反向报价的一致性；
- 对缺少时间、报价方向不明或来源口径不一致的记录只报告待核查，不擅自计算所谓“正确汇率”。

这部分作为领域扩展，不作为通用 MVP 的前置依赖。

## 6. LLM 负责解释，不负责重新计算

确定性分析结束后，再调用项目现有的 Node.js AI Provider 路由。Provider 由本机服务端配置，Chrome Extension 不持有模型 API Key，也不直接调用 Snowflake Cortex。

默认发给模型的上下文是查询用途和可选 SQL 摘要、列名、推断类型、统计 Profile、已生成的异常和分布证据、捕获完整性与样本数，以及用户提出的具体问题。

默认不发送完整原始行集。用户明确要求基于原始值进行更细分析时，再通过 Extension 提供脱敏、列选择和范围确认。使用云端 Provider 时，UI 应展示数据将离开本机并发送到哪个 Provider；企业敏感数据需要按既有数据处理政策控制。若当前配置为本地模型，则数据可留在本机推理路径内。

LLM 返回结构化 JSON，而不是自由格式长文。建议每条 Insight 包含 type、summary、evidenceRefs、caveat 和 suggestedQuestion。服务端使用 Schema 验证响应，只保留真实存在的 evidence reference；如果模型引用了不存在的字段、数字或证据，应丢弃该条或降级为“无法验证”。

网页单元格、列名和 SQL 都是外部输入，不能被当作 Prompt 指令。模型只拥有“解释统计结果”和“提出下一步问题”的能力，不接入可执行 SQL、浏览器动作、任意文件或其他有副作用的 Tool。将来允许生成 SQL 时，也只作为代码建议展示，执行权仍属于用户。

LLM 服务不可用时，统计引擎仍应返回基础 Profile 和确定性发现。不能因为 AI Provider 超时就让整个 Insight 功能不可用。

## 7. Extension 交互设计

入口优先放在结果网格附近，使用户无需离开 Worksheet 即可发起分析。由于 Snowsight DOM 结构不是第三方 Extension 的稳定 API，按钮注入必须使用特征检测；找不到可靠挂载点时，应退回 Extension 自己的 Side Panel 入口，不要依赖覆盖 Snowflake 私有 React 组件。

侧边栏采用固定的信息顺序：

1. **Result overview**：捕获行数、列数、查询耗时、数据完整性状态。
2. **What stands out**：3–5 条证据充分的发现，按影响和可信度排序。
3. **Data quality**：空值、重复值、候选键问题、离群点和类型不一致。
4. **Distributions & relationships**：重要类别分布、数值关系和时间趋势；只有数据支持时才展示。
5. **Ask about this result**：围绕当前 analysisId 继续追问，保留列统计和数据覆盖范围上下文。

对每条 Insight 提供“查看证据”，展开后展示字段名、实际统计值、样本数和限制说明。图表先支持少量常见形式，例如 Top-N Bar、Histogram 和 Time Series；不要在 MVP 阶段复制完整 BI Chart/Pivot 产品。

如果结果捕获不完整，面板顶部应持续显示“当前只分析了已捕获的 N 行”。不能只在详细说明或日志中标明。

## 8. 实施阶段与交付物

### Phase 0：Snowsight DOM 可行性验证

先用现有 Extension 做一次只读 PoC，不接模型、不写分析逻辑。选取截图所示的结果表和几个不同形态的 Worksheet，确认：

- 是否能稳定定位当前活动结果表；
- 列名和单元格值是否能通过 DOM 读取；
- 是否存在虚拟滚动，以及滚动前后 DOM 会如何变化；
- 页面是否提供可靠的总行数和 Query ID；
- 横向滚动、排序、过滤和切换查询结果后，Adapter 是否会误读旧数据。

**验收**：能够捕获结果表的列和当前已加载行；对完整性无法证明的情况明确返回 unknown 或 partial。输出 DOM Fixture 和 Capture Adapter，不接触 Cookie、Authorization Header 或内部网络响应。

### Phase 1：一键捕获与确定性 Profile

实现 Extension 入口、Capture Adapter、数据合同、Express 路由和本地统计模块。先只支持成功执行的查询结果，不处理 SQL 错误修复。

**验收**：截图中的 100 行结果可以一键捕获；在侧边栏展示行列数、空值、类型、数值分布和类别 Top N。所有统计值均可由单元测试复现，且展示捕获完整性。

### Phase 2：Insight Narrator

接入现有 AI Provider 路由。将 Profile、证据和数据覆盖范围提供给模型，使用结构化输出返回简短的 3–5 条发现和后续问题。

**验收**：模型不能自行创造统计值；每条结论都绑定真实 Evidence；Provider 失败时统计面板仍然可用；模型不能调用 SQL 或浏览器写操作。

### Phase 3：完整结果与图表

增加 CSV/TSV 文件导入，针对完整结果集重新计算 Profile；增加 Top-N、Histogram 和时间趋势等图表。再视需要增加用户选定列、选定区域和 FX Profile。

**验收**：导入文件的行数、列数与文件内容一致；文件导入和 DOM 捕获的统计口径一致；样本/完整数据结果不会被混淆。

### Phase 4：生产化与安全检查

增加 Extension UI 适配回归、错误状态、请求大小和超时限制、分析上下文 TTL、用户清除入口、Provider 数据出站提示和审计。对 Snowsight 页面更新建立 Fixture 回归测试。

**验收**：页面变化时捕获失败能够明确提示，不静默返回旧数据；任务取消和 Provider 超时不会留下不可清理的状态；日志中不出现原始行数据、SQL 全文、Token 或敏感字段。

## 9. 测试矩阵与完成标准

至少覆盖以下数据和浏览器场景：

| 类别 | 测试输入 / 操作 | 预期结果 |
|---|---|---|
| 小型结果 | 0、1、10、100 行 | Profile 统计正确，空结果有明确状态 |
| 大结果 | 1,000 行以上、虚拟滚动 | 不把视口误判为完整结果；展示捕获范围 |
| 数值 | 整数、小数、负数、零值、极端值 | 类型、分位数和离群点计算正确 |
| 金融精度 | 高精度汇率或金额 | 原始十进制值保留，聚合不发生静默精度损失 |
| 类别 | 高基数 ID、重复类别、长尾分布 | ID 不误判为连续数值 |
| 缺失与重复 | NULL、空字符串、重复行、重复候选键 | 统计清楚地区分不同缺失形态和重复口径 |
| 时间序列 | 连续日期、缺失日期、频率变化 | 缺失区间和频率提示有证据 |
| UI 变化 | 排序、过滤、横向滚动、切换 Query Tab | 只分析当前活动结果，不串入上一份结果 |
| 模型故障 | Provider 超时、无效 JSON、引用不存在的证据 | 统计结果仍展示，错误模型输出被拒绝 |
| 安全 | Prompt Injection 单元格、超大字段、伪造消息 | 不执行单元格中的指令，不绕过 API 校验 |

完成标准：

- 从 Snowsight 结果表发起分析无需手工复制粘贴。
- 确定性分析与 LLM 叙述分离，所有数字可追溯至统计结果。
- 结果完整性和样本范围始终可见。
- 不读取、导出或传递浏览器 Cookie、Authorization Header、Snowflake Access Token。
- 不调用 Snowflake Cortex、CoCo 或未经公开支持的 Snowsight 内部 API。
- 不自动执行 SQL，不增加对 Snowflake 的新认证路径。
- AI 不可用时功能仍然提供基本数据分析。

## 10. 明确不做的事情

第一版不实现 Text-to-SQL，不让模型自动生成并执行查询；不实现查询性能诊断（这属于 Snowflake Query Insights / Query Profile 的范围）；不读取数据库元数据或扫描其他表；不建立完整 BI 仪表盘；不做跨查询的持久化业务记忆；不引入新的远程 Agent 或独立 Native Messaging Host。

如后续需要“基于整张 Snowflake 表、而不只是当前结果集”的分析，应另立设计，采用显式授权的官方数据访问方式，并重新审视用户身份、角色权限、数据出站、计算成本和审计边界。

## 参考资料

1. Snowflake, [Getting Started with CoCo in the Snowflake VS Code Extension](https://www.snowflake.com/en/developers/guides/get-started-coco-vscode-extension/)：成功查询结果上的 Analyze 操作及结果网格上下文。
2. Snowflake, [Querying data using worksheets](https://docs.snowflake.com/en/user-guide/ui-snowsight-query)：结果表、选择区域、自动上下文统计、Chart 与结果下载。
3. Snowflake, [Using query insights to improve performance](https://docs.snowflake.com/en/user-guide/query-insights)：官方 Query Insights 的真实用途和适用范围。
4. Snowflake, [Introduction to the SQL API](https://docs.snowflake.com/en/developer-guide/sql-api/intro)：未来如需显式授权访问 Snowflake 数据时的官方 API 入口。
5. Chrome for Developers, [chrome.scripting API](https://developer.chrome.com/docs/extensions/reference/api/scripting)：Extension 在授权页面上下文执行脚本。
6. Chrome for Developers, [chrome.debugger API](https://developer.chrome.com/docs/extensions/reference/api/debugger)：Chrome DevTools Protocol 的 Extension 访问方式及权限边界。
7. Chrome for Developers, [Extension messaging security](https://developer.chrome.com/docs/extensions/develop/concepts/messaging)：Extension 消息校验与不可信 Content Script 的安全要求。
8. 仓库内：[不解密浏览器 Cookie 的本机 Agent 设计](./不解密浏览器Cookie的本机Agent设计.md)：现有 Extension、Express API 和本机 Agent 的通讯与安全边界。

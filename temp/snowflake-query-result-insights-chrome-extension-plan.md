# 用自有 AI Agent 实现 Snowflake Query Insights

> 更新日期：2026-12-23  
> 状态：实施计划  
> 目标：用户在 Snowsight 执行 SQL 后，通过自己的 Chrome Extension 把当前查询结果交给本机 AI Agent，让 Agent 自主探索数据、找出值得注意的现象，并支持连续追问。整个方案不使用 Snowflake Cortex / CoCo。

## 1. 要实现的体验

用户执行 SQL 后，点击 Extension 的 **Quick Insights**。Agent 读取当前 SQL、列定义和查询结果，先给出一段简短判断，再列出最值得关注的发现。每条发现都能展开查看分析依据；用户可以继续问“按币种拆开看看”“这个异常是哪些记录造成的”“画出趋势”等问题，Agent 在同一份查询结果上继续分析。

这不是固定的统计报表。Agent 应根据每次查询的内容决定分析方向。例如，面对截图中的汇率相关结果，它可以先识别货币对和字段含义，再决定是否检查币种分布、重复货币对、报价方向、异常值或不同币种之间的关系。面对客户订单、基金持仓或价格数据，则应选择不同的分析路径。

Snowflake CoCo 的 VS Code Extension 已展示了类似交互：成功查询结果上出现 Analyze 操作，用户点击后把结果网格交给 CoCo 解释和追问，无需手工复制行。本方案复用这种交互方式，但把 Agent Runtime、模型和分析工具放在自己的本机服务中。[Snowflake CoCo：Analyze query results](https://www.snowflake.com/en/developers/guides/get-started-coco-vscode-extension/)

## 2. 核心设计：一个 Agent，自主调用分析工具

第一版不需要多 Agent，也不需要先开发一套固定的 Insight 规则引擎。使用现有 Node.js Agent Runtime 和 AI Provider，由一个 Data Analyst Agent 负责规划分析、调用工具、验证发现和组织结果。

Agent 不应把整份结果集直接塞进 Prompt。结果数据留在本机，Agent 通过工具按需检查和查询。这样模型看到的是数据结构、少量样本和工具返回的分析结果，而不是被大量原始行占满的上下文。

建议提供三个通用工具：

### 2.1 inspect_result

输入当前分析会话的 datasetId，返回：

- 列名、类型提示和列数量；
- 可读取的总行数、当前捕获行数及数据覆盖状态；
- 一小段代表性样本；
- 必要的基础概况，例如空值、不同值数量和数值范围（可由工具即时计算，不做成独立的规则产品）。

这个工具帮助 Agent 先理解数据。它不负责直接生成 Insight，也不预先决定应该分析哪些业务问题。

### 2.2 query_result

允许 Agent 对本次查询结果执行只读 SQL，按需进行分组、过滤、聚合、排序、关联式比较和抽样。

建议将捕获的结果集临时加载到本机内嵌的 DuckDB，作为一个只读的临时数据集。Agent 通过 query_result 调用 DuckDB，查询范围只能是当前 datasetId 对应的数据，返回结果设置行数和数据量上限。

例如，Agent 发现结果可能是外汇货币对数据后，可以自行生成类似下面的分析查询：

~~~sql
SELECT
    BASE_CURRENCY_ID,
    COUNT(*) AS pair_count,
    COUNT(DISTINCT QUOTE_CURRENCY) AS quote_count
FROM current_result
GROUP BY BASE_CURRENCY_ID
ORDER BY pair_count DESC
LIMIT 20;
~~~

如果 Agent 怀疑有重复货币对，可以再查询相同 Base / Quote 组合的重复情况；如果发现数据包含日期和汇率字段，则可继续检查时间变化和极端报价。具体执行哪些查询由 Agent 根据当前数据决定，不在应用代码中硬编码。

这相当于给 Agent 一个针对当前结果集的分析工作台。它可以多次查询、比较结果、调整假设，而不是只对首屏的几行文本做一次总结。

### 2.3 render_chart

Agent 判断某项发现适合可视化时，返回标准化图表描述（建议采用 Vega-Lite 风格的 JSON），Extension 负责渲染。

图表数据必须来自 query_result 的实际返回值。不要让模型自行编造图表数据，也不需要让 Agent 生成 HTML 或 React 代码。

MVP 先支持常见的 Bar、Line、Scatter 和 Histogram。图表是 Insight 的表达方式，不需要单独建设图表 Agent。

## 3. Agent 的分析过程

用户点击 Quick Insights 时，发送一个固定任务目标：

> Review the current SQL result. Identify the most interesting and actionable findings. Explore the data using the available tools before making claims. Explain what stands out, show the evidence, state limitations, and suggest useful follow-up questions.

Agent 在一次任务中自主完成以下工作：

**理解数据。** 调用 inspect_result，读取 SQL、列定义、样本和数据覆盖状态。结合列名、类型及 SQL 的 SELECT、JOIN、WHERE、GROUP BY 等信息，推断这份结果表达的业务对象和粒度。对无法确定的含义明确标记，不要臆测。

**提出分析方向。** 根据数据结构形成少量待验证的假设，例如类别是否过度集中、时间序列是否出现突变、数值之间是否存在关系、是否有重复记录或明显离群值。不要对所有数据套同一套检查清单，也不要为了凑数量制造发现。

**调用工具验证。** Agent 自己决定执行什么 SQL。一次分析可以有多轮工具调用：先查看分布，再针对异常类别细分，最后检查相关记录。发现值得进一步研究的现象时，可以继续查询；没有必要时就停止。

**形成并检查结论。** 每条 Insight 都要有可复核的证据，例如字段、分组条件、数值、样本量和实际执行过的 SQL。Agent 应区分观察事实与业务解释：数据集中度是事实，集中度是否构成业务风险需要业务上下文。相关性不能写成因果关系；数据不足时应明确说明。

**返回结果。** 优先展示少量高价值发现，而不是罗列所有统计项。通常给出 3–5 条；没有足够发现时可以少于 3 条。

这个过程应由 Agent Tool Calling Loop 完成，不需要人为规定“先跑十种统计，再让模型总结”的流水线。应用负责提供工具、权限和执行边界，Agent 负责决定分析步骤。

## 4. Agent 输出格式

Agent 返回结构化结果，便于 Extension 稳定渲染。建议包括：

~~~json
{
  "overview": "对当前查询结果的简短理解",
  "findings": [
    {
      "title": "发现标题",
      "observation": "数据中实际观察到的现象",
      "interpretation": "可能的业务含义及其成立条件",
      "evidence": [
        {
          "description": "分组统计或异常记录",
          "toolCallId": "对应的工具调用",
          "sql": "实际执行的 SQL",
          "resultRef": "本机结果引用"
        }
      ],
      "confidence": "high",
      "caveats": ["样本范围或业务口径限制"]
    }
  ],
  "charts": [],
  "suggestedQuestions": [
    "可以继续调查的问题"
  ]
}
~~~

重点是 evidence 必须来自真实工具调用，不能只让模型在回答中声称“经过统计”。界面可以展开 SQL 和结果摘要，让用户检查 Agent 如何得出结论。

## 5. Extension 与本机 Agent 的分工

沿用现有 Chrome Extension → Express.js API → Node.js Agent 的通信方式。无需改变现有 Provider 配置，也不需要引入 Snowflake Cortex。

| 部分 | 负责的工作 |
|---|---|
| Chrome Extension | 识别当前 Snowsight Worksheet 和成功的结果网格，捕获 SQL、列和结果行；显示 Insight 面板与追问输入框 |
| Express.js | 接收捕获结果，创建临时 dataset，启动 Agent Run，转发状态和最终结果 |
| Node.js Agent | 理解查询、规划分析、调用分析工具、验证发现、生成结构化 Insight |
| DuckDB | 在本机对当前捕获的数据执行 Agent 生成的只读 SQL |
| AI Provider | 提供 Agent 推理与 Tool Calling；沿用项目已有 Provider 选择方式 |
| Extension UI | 渲染发现、证据、图表，并将后续问题发送到同一个 Agent 会话 |

数据捕获只需要解决一件事：把用户当前看到的成功查询结果可靠地交给 Agent。第一步先验证 Snowsight 结果网格是否能从现有 Extension 读取，以及能读取多少行。不能确认完整性时，明确告诉 Agent 当前只是部分结果，Agent 的发现也必须带上这个范围限制。不要把浏览器 DOM 中已渲染的行数误当成完整查询结果。

本次功能不需要自动重新执行 SQL，也不需要访问 Snowflake 私有接口。若以后需要分析超出当前结果网格的数据，再单独设计显式授权的数据访问能力；这不是第一版的前提。

## 6. 侧边栏交互

用户点击 Quick Insights 后，Extension 打开自己的侧边栏，并展示 Agent 的分析结果。

主视图只保留四部分：

- **Overview**：Agent 对查询结果的理解，以及当前分析的数据范围。
- **What stands out**：按重要性排列的 Insight。点击后展开观察、解释、证据和 SQL。
- **Charts**：Agent 判断有价值时才显示图表，不强制每次生成。
- **Ask about this result**：继续提问，复用当前 datasetId 和 Agent 会话。

用户可以要求 Agent 深挖某个发现、改变分组维度、检查某些记录或生成另一张图。后续问题仍然围绕这份结果集，不重新捕获、不重新开始一轮完整分析。

## 7. 实施计划

### Phase 1：结果上下文接入

在现有 Extension 中增加 Quick Insights 入口，验证 Snowsight 当前查询结果的捕获方式。把 SQL、列定义、样本和可捕获行发送到 Express API。

交付：Result Context 接口、Snowsight Capture Adapter、最小侧边栏入口。

验收：对截图中的结果表能够捕获列和行；切换 Worksheet 或重新执行 SQL 后不会误用旧结果；明确报告捕获范围。

### Phase 2：Agent 与分析工具

新增 Data Analyst Agent，使用现有模型 Provider。实现 inspect_result、query_result 和临时 dataset 管理。query_result 通过 DuckDB 对本次结果集执行只读 SQL。

交付：Agent Instructions、Tool Schema、Agent Tool Calling Loop、DuckDB 临时数据集和工具调用记录。

验收：Agent 能根据同一份结果自主执行多轮不同的 SQL 分析，并根据工具返回调整下一步；不是固定调用一组预设统计函数。

### Phase 3：Insight 展示与追问

定义 Insight JSON Schema，在 Extension 侧实现发现列表、证据展开、SQL 展示、图表和追问。

交付：Insight Renderer、Chart Renderer、同一分析会话的 follow-up。

验收：首轮分析能展示有证据的发现；追问可以继续调用工具并引用当前数据；模型输出不符合 Schema 时给出明确错误，不显示伪造证据。

### Phase 4：大结果集与质量改进

根据 Phase 1 的实际捕获能力，处理虚拟滚动和大结果集。必要时支持用户通过 Snowsight 原生下载 CSV/TSV 后导入本地分析会话。再用实际业务数据评估 Agent 的分析质量，调整指令和工具描述。

验收：明确区分完整数据与部分数据；大结果集不会无提示地截断；分析结果可以通过对应 SQL 和数据复核。

## 8. 第一版明确不做

不开发固定 Insight Rule Engine，不做独立的统计分析产品，不引入多 Agent，不做通用 Text-to-SQL，不允许 Agent 自动执行新的 Snowflake 查询，不做跨 Worksheet 数据探索，也不建设长期业务记忆。

第一版只回答一个问题：**对用户刚执行出来的这份查询结果，AI Agent 能不能像一个熟悉数据分析的同事一样，自己探索、验证，然后告诉用户最值得关注的内容？**

## 参考资料

1. Snowflake, [Getting Started with CoCo in the Snowflake VS Code Extension](https://www.snowflake.com/en/developers/guides/get-started-coco-vscode-extension/)：Analyze 操作把已执行查询的结果网格交给 Agent 解释并支持后续对话。
2. Snowflake, [Querying data using worksheets](https://docs.snowflake.com/en/user-guide/ui-snowsight-query)：Snowsight 结果网格、选择范围、上下文统计及 CSV/TSV 下载能力。
3. Snowflake, [Cortex Agents](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents)：Agent 规划、Tool Calling、代码执行和图表工具的产品化参考。这里仅借鉴 Agent 工作模式，不使用 Cortex。
4. 仓库内，[不解密浏览器 Cookie 的本机 Agent 设计](./不解密浏览器Cookie的本机Agent设计.md)：沿用现有 Chrome Extension、Express.js 和本机 Agent 通讯架构。

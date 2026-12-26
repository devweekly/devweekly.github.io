# 生产运行与岗位职责

## 1. 运行分层

| 层 | POC 基线 | 是否必选 | 业务责任 |
|---|---|---|---|
| Agent Runtime | LangChain Deep Agents | **必选** | Supervisor、Skills、Subagents、工具调用和上下文管理 |
| 结构化数据源 | Snowflake | **必选** | 财务事实、指标定义、期间和来源追溯字段 |
| Snowflake 接入 | Deep Agents 内的参数化 Tool | 必需薄适配 | 固定查询、最小权限和 As-of 条件；不要求独立 MCP / API 服务 |
| 模型 | Deep Agents 兼容模型 | 运行时需要，供应商可选 | 语言理解和研究组织；不作为事实来源 |
| 报告输出 | Markdown / JSON | 最小 POC 需要 | 直接交付可复核结果，不要求额外内容管理系统 |
| 对象存储 | 企业现有存储 / S3 | 可选 | 保存大文件、快照和历史工件 |
| 辅助分析 | DuckDB / Parquet | 可选 | 只有 Snowflake 与确定性代码无法经济满足需求时才引入 |
| 工具协议 | MCP / 内部 API | 可选 | 有跨进程、跨团队复用需求时再增加 |
| 可观测性 | 现有应用日志 / LangSmith | LangSmith 可选 | Trace、调试和成本归因 |

不要再自建已经由 Deep Agents 提供的 Agent Loop、Subagent 或通用任务状态服务。POC 先完成 Snowflake + Deep Agents 的端到端闭环；其他平台能力按实际问题引入。

## 2. Deep Agents 部署方式

最小 POC 直接使用 Deep Agents SDK。下表中的 Managed Agents 和 Agent Server 是部署选项，不是 POC 的必选组件。

| 部署方式 | 适用情况 | 企业侧要承担 / 核验的事项 |
|---|---|---|
| LangSmith Managed Agents | 希望由服务托管 Agent Server、运行环境和调度能力 | 数据处理条款、部署区域、网络访问、工具连接、日志保留、费用和供应商审查 |
| Deep Agents SDK / Agent Server 自行托管 | Agent 必须运行在企业云账户或私有网络，需要自定义身份、Snowflake 和内部服务连接 | 服务部署、运行扩缩容、Checkpointer / Store、密钥轮换、版本升级、故障恢复 |

两种方式采用同一套 Skills、Tools、来源规则和业务审批。正式上线前必须由平台、安全和业务负责人共同确认部署方式，不能只根据开发便利性决定。

## 3. 岗位责任

下表描述必须有人承担的工作，不表示每项工作都要单独启动一个 Agent。首份报告可以由一个 Supervisor 调用工具顺序完成；只有任务独立且并行确实有收益时才增加 Subagent。

| 角色 | 负责内容 | 必须审批的事项 |
|---|---|---|
| 业务负责人 / 研究员 | 提供问题范围、审阅重要结论 | 关键业务判断、最终报告 |
| Supervisor | 分解任务、选择方法、汇总交付 | 不得自行越权审批 |
| 披露资料 Agent | 获取原始披露、定位原文 | 重大引用由研究员抽查 |
| 财务数据 Agent | 查询和核对财务指标 | 异常数值和口径差异 |
| Skeptical Reviewer | 检查反向证据和结论过度延伸 | 重大争议由业务负责人裁决 |
| 平台 / 数据管理员 | 数据、工具权限、来源、运行成本 | 新工具、新来源、写权限 |

## 4. 工具权限与查询边界

POC 的必需数据工具只有一个：
- **Snowflake Financial Data Query**：作为 Deep Agents 内的应用 Tool，按固定业务参数读取已授权的 Snowflake 对象 / View，不向 Agent 暴露任意 SQL 或数据库凭据。

以下工具按实际数据覆盖和业务流程选用，不是 POC 前置依赖：
- SEC / 公司 IR Search / Fetch：Snowflake 未覆盖原文或需要独立核对时再接入；
- Read File / Evidence Lookup：来源原文需要文件级回读、且 Snowflake 未提供所需内容时再接入；
- Export：如应用已有报告输出功能，直接复用；需要独立文件管理时再扩展。

默认关闭：
- Shell 和任意命令执行；
- 外部邮件、社交媒体发布和工作台写入；
- 交易、账户操作和其他有副作用工具；
- 未经审批的外部数据源；
- 任意文件删除和覆盖。

### 4.1 As-of 与 ACL 的唯一执行点

Snowflake 是必选数据源，但不能把数据库连接交给模型自由使用。Agent 不得提交自由 SQL，也不得获取可自行查询整个账户的凭据。POC 通过 Deep Agents 内的 Snowflake Tool 暴露固定业务查询；Tool 使用最小权限角色，仅访问批准的数据库对象 / 视图。As-of 条件在固定查询中执行。Snowflake Row Access Policy 可作为加强控制的可选能力（该功能要求 Enterprise Edition 或更高版本），不把它写成所有 POC 环境的硬性前提。

Financial Data Query 由 Deep Agents Tool 内的查询函数实现；当部署环境需要独立服务时才拆出服务进程。输入仅接受经过 Schema 校验的参数：`issuer_ids`、`metric_ids`、`period_start`、`period_end`、`as_of_instant`、`source_policy_version`，以及可选的 `segment_ids`。禁止接收 SQL 片段、表名、列名或任意表达式。

Snowflake Tool 执行时必须依次完成：
1. 从已认证会话取得 user / tenant / dataset 权限，不接受 Agent 自报身份；
2. 校验 issuer、metric、期间是否在授权范围；
3. 校验 source_policy_version 是否为该任务批准的版本；
4. 将查询参数绑定到 Snowflake 固定 SQL 模板或批准的 View；不接受 SQL 片段、表名或列名；
5. 在 Snowflake 授权对象及固定查询条件中执行 `public_available_at <= as_of_instant`、来源 allowlist、版本有效性和数据范围过滤；
6. 返回结果时附带 `data_snapshot_id`、`as_of_instant`、实际使用的 Fact IDs、来源版本及过滤策略版本；
7. 对拒绝、空结果、时间不确定和工具错误返回不同状态，不得用空数组混淆。

唯一查询入口是受控 Snowflake Tool；Prompt、Skill 和 Agent 文件权限只是辅助约束，不能作为安全边界。是否另建 Financial Data Query 服务、是否物化快照、是否使用 Row Access Policy，均由部署和数据治理需求决定；不能因此把额外基础设施变成 POC 的先决条件。

**验收要求：** AUTH-01、TIME-02、TIME-05 和 QUERY-01/02 必须证明：缺少 As-of 参数会被拒绝；指定未授权 issuer 会被拒绝；任意 SQL 输入会在 Schema 层拒绝；同一参数在同一 Snowflake 数据版本 / 快照标识下返回可复现结果。

## 5. 来源与时间控制

数据字段及对象关系以 [金融研究数据与证据契约](./data-contracts.md) 为准；历史时间过滤以 [As-of 与期间语义](./as-of-and-period-rules.md) 为准。

每个资料对象需记录：
- 来源 URL / 文档 ID；
- 发布日期；
- 报告期和期末日；
- 文件版本或内容 Hash；
- 许可 / 使用条款状态；
- 下载 / 入库时间；
- public_available_at（首次公开可获得时间）；
- accepted_at / filed_at（监管接收 / 提交时间，单独保存）；
- retrieved_at / ingested_at（系统获取 / 入库时间，单独保存）；
- As-of 是否通过及判定依据；
- 原始版本、重述版本和 supersedes 关系。

历史 As-of 查询必须在来源查询或数据查询层执行 public_available_at 过滤。period_end 早于 As-of 不代表资料在 As-of 时已经公开；retrieved_at 也不能代替公开时间。只有 retrieved_at、没有可核验公开时间的来源必须标记 TIME_UNCERTAIN，不得自动纳入确定性结论。

## 6. 费用与运行限制

在真实报告运行前，不预设 Token 数、工具调用数、文件数或并发 Agent 的统一上限。这些值会随公司数量、文件大小、报告类型和模型变化；没有运行记录就给出固定数字，只会制造虚假的精确感。

每种 Recipe 上线前由业务负责人和平台管理员填写并批准：

| 项目 | 需要确定的限制 | 依据 |
|---|---|---|
| 模型费用 | 单任务硬预算和告警线 | 至少数次真实报告的费用分布及业务可接受成本 |
| 工具调用 | 调用总量、单工具超时和速率限制 | 工具供应商限制及实际任务调用记录 |
| 文件读取 | 单任务文件数、总字节数和单文件大小 | 真实披露资料规模与解析服务限制 |
| 并行任务 | 并发 Subagents 和工具并发 | 任务独立性、供应商限流和汇总开销 |
| 重试 | 按错误类型设定次数和退避策略 | 只读工具错误率及是否具备幂等性 |
| 外部副作用 | 首期设为 0 | 只有审批、幂等和审计流程齐备后才重新评估 |

预算执行点固定为两层：模型费用由统一 Model Integration 包装器在每次请求前预留预算、请求后按供应商实际 usage 结算；工具调用次数、文件读取量和外部 API 费用由 Tool / MCP 服务端计数。预算状态按 run_id 持久化，所有并发调用通过原子预留避免超发。达到硬上限后，服务端拒绝新增非关键请求，Runtime 将运行标记为 PARTIAL，并交付已核实部分；不得让 Agent 自行提高预算。重试必须使用有限次数和退避策略；只读请求可按错误类别重试，写入请求必须先按 idempotency_key 查询结果。试运行记录足够后，再根据实际费用和失败数据确定正式阈值。

## 7. 人工审批点

必须由人审：
- 新增数据源或更改来源范围；
- 访问受限数据或改变许可策略；
- 调用有副作用的工具；
- 影响结论的重大口径冲突；
- 投资立场、风险评级或正式对外报告；
- 预算上限提高或运行范围扩大。

## 8. 故障与升级

| 情况 | 处理方式 |
|---|---|
| 来源无法访问 | 标记 SOURCE_UNAVAILABLE，尝试批准的备用来源 |
| 未检索到目标信息 | 区分 NOT_SEARCHED 与 NOT_DISCLOSED |
| 财务指标定义不清 | 停止比较，向业务负责人说明口径差异 |
| 工具 / 模型失败 | 按有限重试策略执行，保留错误记录 |
| 费用接近上限 | 停止新增非关键检索，先完成已取得证据的交付 |
| 重要结论缺少依据 | 标记 UNVERIFIED，不可作为确定结论发布 |
| Agent 生成错误引用 | 退回核对原文，错误引用不得进入报告 |

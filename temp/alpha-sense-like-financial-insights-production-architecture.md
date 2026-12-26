---
title: "金融 Research Workbench：Snowflake + Deep Agents 生产架构"
date: 2026-12-26
description: "面向投研与企业分析团队的生产架构：管理原始披露、财务数据、Agent 工作流、证据链、权限和报告交付。"
tags: [Finance, Snowflake, Deep Agents, Production, Architecture]
---

# 金融 Research Workbench：生产架构

**目标不是做一个更会聊天的财报机器人，而是把分析师经常重复的资料收集、指标核对、同行比较和报告整理工作，变成团队可以持续使用的业务流程。**

POC 的硬性技术约束只有两项：**Snowflake 是必选数据源，Deep Agents 是必选 Agent Runtime**。金融结构化数据必须从 Snowflake 读取；研究流程必须运行在 Deep Agents 上。模型供应商需要配置，但不锁定某一家。S3、DuckDB、Parquet、MCP、LangSmith、独立 LangGraph 编排、向量数据库和其他存储或计算组件都属于可选项，只有实际需求证明其价值后才引入。

本文是目标生产架构，不代表当前已经完成部署。实际接入、权限、模型服务、数据许可和业务验收见 [上线 Checklist](./deep-research-series/IMPLEMENTATION-CHECKLIST.md)。

## 1. 业务目标和首期范围

### 首期要解决的工作

| 业务任务 | 当前常见工作 | Workbench 要交付的结果 |
|---|---|---|
| 财报跟踪 | 找财报、电话会、历史数据并手工整理 | Earnings Review、财务指标表、管理层表述变化 |
| 同行比较 | 不同公司分别取数，再手工对齐口径 | Peer Comparison、可比指标矩阵、不可比事项 |
| 主题跟踪 | 搜索多份文件，反复检查某个业务主题 | 按主题整理的原始披露、时间线和变化摘要 |
| 观点更新 | 重新检查旧报告中的判断 | 新证据、反向证据、需要调整的观点 |
| 报告复核 | 手工检查数字、引用和结论 | Evidence / Metric Trace、异常清单和审核记录 |

### 首期明确不做

- 不复制 AlphaSense 的专有数据、授权内容或未公开功能；
- 不在没有许可的情况下接入券商研报、分析师一致预期或付费数据库；
- 不以生成长篇报告代替财务数据核验；
- 不把 Agent Memory 当成财务事实库；
- 不自动生成或执行交易建议；
- 不先建设一个包含所有行业、所有研究类型的通用平台。

首期建议围绕 **Earnings Review + Peer Comparison** 两条流程落地。其他场景在这两条流程稳定后按业务需求扩展。

## 2. 生产架构图

图册中的 HTML 可直接浏览，SVG 可用于内部文档和演示。

- [业务交付流程](./deep-research-series/diagrams/business-delivery-flow.html) · [SVG](./deep-research-series/diagrams/business-delivery-flow.svg)
- [Deep Research 开放式工作流](./deep-research-series/diagrams/deep-research-workflow.html) · [SVG](./deep-research-series/diagrams/deep-research-workflow.svg)
- [Generative Grid 批量处理](./deep-research-series/diagrams/generative-grid-pipeline.html) · [SVG](./deep-research-series/diagrams/generative-grid-pipeline.svg)
- [Deep Agents 分工](./deep-research-series/diagrams/deep-agents-team.html) · [SVG](./deep-research-series/diagrams/deep-agents-team.svg)
- [资料与证据链](./deep-research-series/diagrams/evidence-data-chain.html) · [SVG](./deep-research-series/diagrams/evidence-data-chain.svg)
- [生产质量门禁](./deep-research-series/diagrams/production-quality-gates.html) · [SVG](./deep-research-series/diagrams/production-quality-gates.svg)
- [部署与安全边界](./deep-research-series/diagrams/deployment-security-boundaries.html) · [SVG](./deep-research-series/diagrams/deployment-security-boundaries.svg)
- [任务生命周期](./deep-research-series/diagrams/task-lifecycle.html) · [SVG](./deep-research-series/diagrams/task-lifecycle.svg)
- [人工审核闭环](./deep-research-series/diagrams/human-review-loop.html) · [SVG](./deep-research-series/diagrams/human-review-loop.svg)
- [业务上线路线](./deep-research-series/diagrams/business-rollout-roadmap.html) · [SVG](./deep-research-series/diagrams/business-rollout-roadmap.svg)

## 3. 技术架构与职责

| 类别 | 组件 | 是否必选 | 负责什么 |
|---|---|---|---|
| Agent Runtime | LangChain Deep Agents | **必选** | Supervisor、Skills、Subagents、工具调用和上下文管理；POC 不替换为其他 Agent Runtime |
| 结构化数据源 | Snowflake | **必选** | 财务事实、指标定义、期间和来源追溯字段；POC 的数据从 Snowflake 读取 |
| 数据访问 | Deep Agents 内的 Snowflake Tool | 必需的薄适配代码 | 只暴露固定业务参数和批准对象，不要求 MCP 或独立查询服务 |
| 模型 | 任一 Deep Agents 兼容模型 | 运行时需要，供应商可替换 | 理解问题、组织研究和结构化输出；不作为财务事实来源 |
| 计算 | Snowflake 查询或确定性 TypeScript 计算 | 能力必需，实现可选 | 具体计算放在最合适的位置，不预设 DuckDB |
| 文件 / 对象存储 | 企业现有文档平台、S3 或其他存储 | 可选 | 归档大量 PDF、网页快照和正式报告版本时再接入 |
| 辅助查询引擎 | DuckDB、Parquet 等 | 可选 | 只作为本地分析、文件处理或缓存补充，不作为必选数据层 |
| 工具协议 | Deep Agents 原生 Tool、MCP 或内部 API | MCP / 独立 API 可选 | 跨进程、跨团队复用时才增加协议或服务层 |
| 可观测性 | 应用日志、LangSmith 或现有平台 | LangSmith 可选 | 运行、错误和成本诊断 |
| 搜索增强 | FTS / BM25 / Embedding / 向量数据库 | 可选 | 根据实际语料规模与召回效果决定 |

**POC 技术约束只有 Snowflake 和 Deep Agents 两项。** Deep Agents 底层的 LangGraph 是框架实现细节，不另行选型为必选 Runtime。其他技术产品均按需接入；身份校验、最小权限、As-of、来源追溯、审计和人工审批是必须满足的业务控制，但不要求采购某个独立产品。

## 3.1 Deep Agents 的部署方式

Deep Agents 是必选 Runtime；运行方式可按环境选择。最小 POC 可直接使用 Deep Agents SDK，在一个应用进程中配置模型和 Snowflake Tool，不要求先部署 Agent Server、LangSmith Managed Agents、独立调度服务或专门的 Checkpointer / Store。

正式部署时，可以使用企业认可的托管运行环境，也可以自行托管 Deep Agents。部署模式、网络、密钥、日志保留、扩缩容和数据处理条款属于部署评估，不改变 Deep Agents 是必选 Runtime 这一决定。

官方说明：[Deep Agents Overview](https://docs.langchain.com/oss/javascript/deepagents/overview)、[Customize Deep Agents](https://docs.langchain.com/oss/javascript/deepagents/customization)。

## 4. 数据架构：原始资料、业务事实和报告分开保存

数据对象的完整字段定义以 [金融研究数据与证据契约](./deep-research-series/production-playbook/data-contracts.md) 为准；时间过滤和期间计算以 [As-of 与财务期间语义](./deep-research-series/production-playbook/as-of-and-period-rules.md) 为准；指标定义和同行可比边界以 [金融指标字典](./deep-research-series/production-playbook/metric-dictionary.md) 为准。本节的表格只呈现架构层级，不替代这些契约。

### 4.1 文件与交付工件：存储方案可选

POC 不要求配置 S3。原始披露可以通过 Snowflake 中的来源元数据与官方 URL 回溯；报告先以 Markdown / JSON 输出即可。若后续需要归档大量 PDF、网页快照、解析结果或版本化报告，再接入企业已有文档平台、对象存储或 S3。

无论采用哪种存储，文件版本都应保留来源地址、文件类型、发布时间、抓取时间、内容 Hash、许可状态和 supersedes 关系。原始资料不能被 Agent 覆盖；报告版本和审批记录也不能静默覆盖。这里要求的是可追溯能力，不是指定某个存储产品。

### 4.2 Snowflake：必选结构化数据源

Snowflake 是首期唯一必选的结构化财务数据源。POC 从已授权的 Snowflake 数据库 / Schema / View 读取财务事实、指标定义、期间和来源追溯字段。Deep Agents 通过一个最小 Snowflake Tool 访问数据：Tool 只接受 issuer、metric、period、as_of 等业务参数，内部执行固定参数化查询；Agent 不拿到数据库凭据，也不能提交任意 SQL。物理表名和字段映射以实际 Snowflake 数据集为准，不在 POC 中虚构企业现有 Schema。

数据对象的字段、必填项、状态枚举和类型统一以 [机器可读数据契约](./deep-research-series/poc/data-contract.schema.json) 为准。该契约定义逻辑对象，不绑定 Snowflake 以外的物理存储格式；POC 负责把 Snowflake 实际字段映射到 FinancialFact、MetricDefinition、SourceDocument 和 SourceLocation。

生产工具必须按这份 JSON Schema 校验输入与输出。新增或修改字段时，先更新 Schema，再同步 Snowflake 映射、Tool 实现和验证夹具；不能只修改某一份文档。
 
财务数据必须保留原始单位、币种、期间和口径。As-of 由 Financial Data Query 的固定条件明确执行；访问范围由 Snowflake 最小权限角色、授权对象 / 视图及 Tool 参数校验共同限定。若当前 Snowflake Edition 与治理配置支持 Row Access Policy，可用于加强行级过滤，但不把它作为 POC 的额外产品前提。Snowflake Row Access Policies 的适用版本见[官方文档](https://docs.snowflake.com/en/user-guide/security-row-intro)。标准化数据不能替代公司原始披露。

### 4.3 单季度值与累计值

财报中的现金流数据经常按年初至今累计披露。季度值不能直接抄累计金额：

```text
Quarter_t = YTD_t - YTD_{t-1}
```

计算时要确认同一公司、同一财年、同一字段口径和相同币种。跨财年不能直接用上年累计数相减。对于季度差分、重述和 As-of 版本选择，按 [As-of 与财务期间语义](./deep-research-series/production-playbook/as-of-and-period-rules.md) 执行。

## 5. 检索：精确查找与主题发现分开

Snowflake 是 POC 必选的数据入口。检索首先通过 Snowflake 查询已接入的结构化财务事实、指标定义、公司 / 期间元数据，以及 Snowflake 数据集中已有的来源索引和内容记录。是否需要直接回读外部原文，取决于 Snowflake 当前授权数据的覆盖范围与引用粒度；SEC / EDGAR、公司 IR 等直连工具只是补充适配，不是另一个必选数据平台。

建议采用分层检索：

1. **主体与期间解析**：Ticker、CIK、公司别名、财年和报告期。
2. **Snowflake 查询**：优先读取已授权的财务事实、指标、历史版本、内容索引和来源定位。
3. **精确定位**：按主体、指标、期间、来源类型、文档章节和表格定位。
4. **关键词检索**：在已接入内容中查指标、产品名、管理层关键术语和精确短语。
5. **可选补充来源**：只有 Snowflake 覆盖不足或需要独立核对时，才调用 SEC / IR 等外部检索或文件读取工具。
6. **原文回读**：重要结论必须保留来源 URL / 文档版本 / 页码或段落；若原文未包含在 Snowflake 数据集内，再按需获取原文。

关键词检索优先复用 Snowflake 已提供的查询能力或简单代码；FTS / BM25、Embedding 和向量索引是可替换的检索部件，不是业务架构的中心。向量检索是否值得长期运行，要看实际语料量、召回要求、更新频率和运维成本。

## 6. Agent 工作流

### 6.1 Supervisor

Supervisor 负责：
- 解析用户请求和交付范围；
- 检查任务是否缺少关键输入；
- 选择 Earnings Review 或 Peer Comparison；
- 选择所需 Skills；
- 判断是否要委派 Subagents；
- 整合检索与计算结果；
- 触发独立复核和人工审批；
- 形成报告及未完成事项。

### 6.2 首批 Skills

| Skill | 负责内容 | 交付 |
|---|---|---|
| filings-research | 找到原始披露、抽取段落并保留出处 | 来源清单和原文定位 |
| financial-metrics-review | 核对指标定义、期间、单位和公式 | 可复算指标表 |
| evidence-and-contradiction-review | 审查 Claim、反证和口径冲突 | 审核意见和待解决事项 |

### 6.3 Subagents 的使用

只有独立任务才分派给 Subagents：

- 多家公司披露可以按公司分别收集；
- 财报检索与财务数字核验可以在资料具备后并行；
- 重大结论可由独立 Reviewer 查找反向证据。

单个财务数字、简单 SQL 或一个公式不需要多个 Agent。

### 6.4 工作流完成条件

一个步骤不能只以“Agent 已返回文本”判定完成。需要检查：
- 是否覆盖用户指定的对象和期间；
- 是否读取了要求的来源；
- 是否取得可回源的原文位置；
- 关键数字是否通过确定性工具复核；
- 是否留下缺失资料、冲突和未解决事项；
- 是否需要人工审批。

## 7. Evidence：让报告中的每个重要结论都能被检查

每份报告按 Claim 组织证据。Claim 至少区分：

- reported_fact：原始披露直接给出的事实；
- calculated_fact：从已记录数据确定性计算的结果；
- management_statement：管理层的观点、解释或指引；
- analyst_inference：研究人员根据多项证据形成的判断；
- assumption：为了计算或分析而采用的假设。

每个重要 Claim 至少关联：
- 来源文件及版本；
- 首次公开时间（public_available_at）和适用期间；
- 页码、章节、表格或段落；
- 原文摘录或准确定位；
- 相关财务 Fact / Metric Trace；
- 复核状态；
- 反向证据和适用限制。

**若启用 LangSmith，也不要把 Trace 当成 Evidence。** Trace 记录 Agent 做了什么；Evidence 记录业务结论由什么原始资料支持。Claim、Evidence、Source Location 和 Metric Trace 的稳定 ID 与关联字段，统一遵循 [数据与证据契约](./deep-research-series/production-playbook/data-contracts.md)。

## 8. 产品能力分层

| 能力 | 首期 | 后续 |
|---|---|---|
| 财报与公告检索 | SEC / IR 原始来源 | 更多合规授权来源 |
| Earnings Review | 先落地 | 多行业模板和跟踪 |
| Peer Comparison | 先落地 | 大规模公司清单 |
| 财务计算 | Snowflake 固定查询 + 确定性代码 | 更多指标和数据集；DuckDB 仅在确有额外计算需求时选用 |
| 引用与证据 | 原文位置、Claim 关联 | 报告差异和历史追踪 |
| Generative Search | 面向指定公司和期间的自然语言检索 | 跨主题发现 |
| Generative Grid | 后续阶段：先选择固定字段和小批量文档集 | 大批量文档、多维度处理 |
| Monitoring | 先支持人工触发更新 | 定期增量更新和事件通知 |
| Valuation / Forecast | 仅核对输入与确定性公式 | 经业务批准后扩展模型 |
| 报告审批 | 人工审核和版本保存 | 接入企业工作流 |

不要在首期同时建设全量 Monitoring、估值引擎、交易接口和多租户研究平台。

## 9. 模型、费用与运行控制

首期固定一个主要模型版本和可控配置。每次运行记录：
- 模型供应商和 Model ID；
- Skills / Recipe 版本；
- 工具清单和权限范围；
- 输入文件与版本；
- Token、工具调用、耗时和总费用；
- 失败、重试和人工修改；
- 报告版本和审批状态。

预算控制在服务端执行。达到上限时优先交付已核实内容，并解释未完成部分；不得自动放宽权限或增加预算。

单份报告成本包括模型、搜索 / 抽取、数据服务和人工复核，不只统计 Token 费用。

## 10. 安全与企业运行要求

- 用户和团队身份由企业身份系统确认；
- 每个 Tool / MCP 服务执行权限检查；
- 来源许可和数据处理条款在接入前确认；
- As-of 在检索或数据查询层执行；
- 财务数据默认只读；
- 原始文件禁止 Agent 覆盖或删除；
- 邮件、发布、交易及外部写入必须单独审批；
- 密钥不写入 Prompt、文件工件或日志；
- 外部文档内容视为不可信数据，不允许其中的指令改变工具权限；
- 按企业政策设置访问记录、数据保留、删除和审计。

## 11. 从业务试用到正式生产

### 阶段 1：单一流程

选择 Earnings Review 或 Peer Comparison，配置一个 Supervisor、三项 Skills、批准的数据源和只读工具。所有报告由分析师审核。

### 阶段 2：团队日常使用

统一公司主体、指标定义、报告模板和来源登记；把重复步骤维护为 Skills 和 Recipes；按现有日志记录失败、费用和耗时；需要更完整追踪时再接入 LangSmith。

### 阶段 3：受控生产

接入企业身份、数据权限、审计、预算、并发、超时、告警和失败恢复；明确报告签核责任。

### 阶段 4：按业务价值扩展

增加批量文档分析、主题跟踪、Monitoring、更多行业和估值 / 风险流程。每个新增场景都要有业务使用者、数据来源、权限方案和验收责任。

## 12. 业务验收

是否进入下一阶段，不看 Agent 数量、报告字数或新技术组件多少，而看：

- 报告是否覆盖用户实际需要；
- 关键财务数字是否准确且可复算；
- 重要结论是否有原始来源；
- 分析师整理资料和核对信息的时间是否下降；
- 因数字、引用和口径错误造成的返工是否下降；
- 单份报告的总成本是否可接受；
- 业务负责人是否愿意把流程纳入日常工作。

具体指标和检查门槛见 [生产业务验收说明](./deep-research-series/production-playbook/acceptance.md)；可重复验证场景见 [报告验证用例](./deep-research-series/production-playbook/report-validation-cases.md)。

## 13. 相关实施资料

- [金融 Deep Research 生产落地系列](./deep-research-series/README.md)
- [生产业务手册](./deep-research-series/production-playbook/README.md)
- [生产落地 Checklist](./deep-research-series/IMPLEMENTATION-CHECKLIST.md)
- [数据与证据契约](./deep-research-series/production-playbook/data-contracts.md)
- [As-of 与期间语义](./deep-research-series/production-playbook/as-of-and-period-rules.md)
- [金融指标字典](./deep-research-series/production-playbook/metric-dictionary.md)
- [报告验证用例](./deep-research-series/production-playbook/report-validation-cases.md)
- [Deep Agents 生产架构与职责边界](./deep-research-series/09-deep-agents-framework-mapping.md)
- [ADR-003：Snowflake + Deep Agents 是 POC 的两项必选技术](./deep-research-series/decisions/ADR-003-required-snowflake-and-deep-agents.md)
- [Deep Research 与 Generative Grid 双工作流设计](./alpha-sense-like-deep-research-and-generative-grid-production-design.md)
- [官方 Deep Agents 文档](https://docs.langchain.com/oss/javascript/deepagents/overview)
- [LangGraph Checkpointers](https://docs.langchain.com/oss/javascript/langgraph/checkpointers)
- [LangSmith Tracing](https://docs.smith.langchain.com/observability)

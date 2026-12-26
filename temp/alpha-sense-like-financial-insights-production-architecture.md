---
title: "金融 Research Workbench：S3 + DuckDB + LangChain Deep Agents 生产架构"
date: 2026-12-26
description: "面向投研与企业分析团队的生产架构：管理原始披露、财务数据、Agent 工作流、证据链、权限和报告交付。"
tags: [Finance, Deep Agents, S3, DuckDB, LangChain, Production, Architecture]
---

# 金融 Research Workbench：生产架构

**目标不是做一个更会聊天的财报机器人，而是把分析师经常重复的资料收集、指标核对、同行比较和报告整理工作，变成团队可以持续使用的业务流程。**

首期技术基线为 **S3 + DuckDB + LangChain Deep Agents**。模型通过 LangChain Model Integrations 接入经批准的模型，OpenAI 为首批候选；最终供应商和版本须经企业数据与安全审批。Deep Agents 负责组织工作，DuckDB 负责确定性数据查询，原始披露和正式报告保存在业务侧受控存储中。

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

| 组成 | 首期选择 | 负责什么 | 不负责什么 |
|---|---|---|---|
| Agent Harness | LangChain Deep Agents | Supervisor、Skills、Subagents、工具调用、上下文管理 | 企业数据权限和财务事实权威性 |
| Runtime | LangGraph（Deep Agents 底层） | 运行状态、Checkpoint、中断和恢复 | 原始资料归档和报告版本管理 |
| Model Integration | LangChain Model Integrations | 接入经批准的模型并提供结构化输出 | 业务流程和工具授权 |
| Tool Access | LangChain Tools / MCP | SEC、公司 IR、文件读取、数据库查询 | 绕过企业权限或来源许可 |
| Raw Data Store | Amazon S3 | 原始文件、快照、解析结果和交付工件 | 多任务并发状态控制 |
| Financial Query | 服务端参数化查询 + DuckDB / Parquet | 在固定 SQL 模板或物化快照上执行 As-of、ACL 和确定性计算 | Agent 任意 SQL、模型式解释和人工判断 |
| Run Observability | LangSmith | 调用追踪、工具错误、时延和成本 | 正式财务档案 |
| Business Access | 企业身份 / API / IAM | 用户、团队、数据权限、审计和发布审批 | Agent 的研究内容组织 |

**原则：优先复用 Deep Agents 和 LangGraph 已有能力。** 不再自建 Agent Loop、通用 Scheduler、Event Store、Method Registry 微服务或 Recipe Compiler。只有真实业务出现现有框架无法覆盖的流程控制缺口时，才考虑增加少量 LangGraph 编排。

## 3.1 Deep Agents 的部署方式

Deep Agents 的运行方式需要在企业部署评审时单独确定。当前官方提供两条路线：

| 路线 | 适合情况 | 需要确认的事项 |
|---|---|---|
| LangSmith Managed Agents | 希望由 LangChain 托管 Agent Server、运行环境和相关基础设施，团队不想自行维护运行服务 | 数据处理条款、区域、网络访问、工具连接、日志保留、费用和企业采购要求 |
| Deep Agents SDK / Agent Server 自行托管 | 必须运行在企业云账户或私有网络，需要自定义 S3 / DuckDB 访问、IAM、网络和运行控制 | 容器 / 服务部署、Checkpointer、Store、密钥、扩缩容、升级和故障处理 |

首期不预设一定自托管或一定使用 Managed Agents。先确认企业数据是否允许交由托管服务处理，以及 SEC / IR、S3、DuckDB 和企业内部系统是否能在目标网络边界内被安全访问，再选运行方式。两种方式使用同一套业务 Skills、Tools 和报告规则。

官方说明：[Deep Agents Overview — Managed Agents 与 SDK](https://docs.langchain.com/oss/javascript/deepagents/overview)、[Customize Deep Agents](https://docs.langchain.com/oss/javascript/deepagents/customization)。

## 4. 数据架构：原始资料、业务事实和报告分开保存

数据对象的完整字段定义以 [金融研究数据与证据契约](./deep-research-series/production-playbook/data-contracts.md) 为准；时间过滤和期间计算以 [As-of 与财务期间语义](./deep-research-series/production-playbook/as-of-and-period-rules.md) 为准；指标定义和同行可比边界以 [金融指标字典](./deep-research-series/production-playbook/metric-dictionary.md) 为准。本节的表格只呈现架构层级，不替代这些契约。

### 4.1 S3：原始文件和交付工件

建议按数据生命周期组织：

```text
s3://<research-bucket>/
  raw/
    sec/
    issuer-ir/
    transcripts/
    licensed-data/
  normalized/
    documents/
    tables/
    company-periods/
  evidence/
    source-locations/
    claim-links/
  reports/
    earnings-review/
    peer-comparison/
  runs/
    run-manifests/
    tool-logs/
    approvals/
```

每个原始文件至少保存：

- source URL / document ID；
- issuer / entity；
- 文件类型和来源类别；
- publication date；
- reporting period / period end；
- ingestion timestamp；
- content hash；
- license / usage status；
- 访问级别和保留策略。

原始文件不可被 Agent 覆盖。标准化文件和报告使用新版本写入，不能覆盖历史输入。每个文件版本必须记录 public_available_at、retrieved_at、内容 Hash、许可状态和 supersedes 关系；仅有网页 URL 不足以还原某次历史运行。

### 4.2 DuckDB：业务查询和确定性计算

DuckDB 首期负责受控查询进程中的确定性分析；结构化数据以 Parquet 为主，原始文件和规模化对象存储留在 S3。Agent 不直接连接 DuckDB，也不提交自由 SQL；只调用服务端参数化 Financial Data Query，由服务端执行 As-of、来源策略和 ACL。DuckDB 的只读连接不是行级权限边界。具体输入和执行规则见[运行与岗位职责](./deep-research-series/production-playbook/operations.md)。

首期核心数据对象：

| 对象 | 主要字段 | 用途 |
|---|---|---|
| company | entity_id、ticker、CIK、name、aliases | 统一公司主体 |
| source_document | source_document_id、issuer_id、document_type、public_available_at、accepted_at、retrieved_at、source_version、content_sha256、license_status | 原始文件及其可用时间、版本和许可 |
| source_location | source_location_id、source_document_id、source_version、page / section / table / paragraph / XBRL locator | 稳定原文定位 |
| financial_fact | fact_id、entity_id、concept_id、period、dimensions、value、unit、currency、basis、source_location_id | 原始财务事实 |
| metric_definition | metric_id、definition_version、formula、scope、period_semantics、comparability_status | 指标口径 |
| metric_trace | metric_trace_id、metric_id、input_fact_ids、formula / query、result、data_snapshot_id、as_of_instant | 可复算计算轨迹 |
| evidence | evidence_id、source_document_id、source_location_id、evidence_type、excerpt | 结论支持或反向证据 |
| claim | claim_id、report_id、claim_type、text、status、risk_level | 报告中的关键结论 |
| claim_evidence | claim_id、evidence_id / metric_trace_id、relation、review_status | Claim 与证据 / 计算结果关系 |
| run_manifest | run_id、user_id、scope、as_of_instant、source_policy_version、metric_dictionary_version、data_snapshot_id、model、skills、status | 可还原的运行记录 |
| report_artifact | report_id、run_id、version、uri、approval_status | 报告版本和审批 |

财务数据必须保留原始单位、币种、期间和口径。标准化数据不能替代公司原始披露。

### 4.3 单季度值与累计值

财报中的现金流数据经常按年初至今累计披露。季度值不能直接抄累计金额：

[
Quarter_t = YTD_t - YTD_{t-1}
]

计算时要确认同一公司、同一财年、同一字段口径和相同币种。跨财年不能直接用上年累计数相减。对于季度差分、重述和 As-of 版本选择，按 [As-of 与财务期间语义](./deep-research-series/production-playbook/as-of-and-period-rules.md) 执行。

## 5. 检索：精确查找与主题发现分开

首期不需要把所有资料都转换为向量再依赖语义检索。对金融披露，精确实体、指标名、表格和期间往往更重要。

建议采用分层检索：

1. **主体与期间解析**：Ticker、CIK、公司别名、财年和报告期。
2. **原始来源查找**：SEC / EDGAR、公司 Investor Relations。
3. **文档定位**：按 Form、MD&A、Segment Results、Risk Factors、Earnings Call 等章节筛选。
4. **关键词检索**：先查指标、产品名、管理层关键术语和精确短语。
5. **语义检索**：仅在主题表述变化、相关段落发现和大文档召回时使用。
6. **原文回读**：所有重要结论回到原始文件和上下文。

FTS / BM25、Embedding 和向量索引是可替换的检索部件，不是业务架构的中心。向量检索是否值得长期运行，要看实际语料量、召回要求、更新频率和运维成本。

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

**不要把 LangSmith Trace 当成 Evidence。** Trace 记录 Agent 做了什么；Evidence 记录业务结论由什么原始资料支持。Claim、Evidence、Source Location 和 Metric Trace 的稳定 ID 与关联字段，统一遵循 [数据与证据契约](./deep-research-series/production-playbook/data-contracts.md)。

## 8. 产品能力分层

| 能力 | 首期 | 后续 |
|---|---|---|
| 财报与公告检索 | SEC / IR 原始来源 | 更多合规授权来源 |
| Earnings Review | 先落地 | 多行业模板和跟踪 |
| Peer Comparison | 先落地 | 大规模公司清单 |
| 财务计算 | DuckDB 只读查询 | 更多指标和数据集 |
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

统一公司主体、指标定义、报告模板和来源登记；把重复步骤维护为 Skills 和 Recipes；通过 LangSmith 检查失败、费用和耗时。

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
- [Deep Research 与 Generative Grid 双工作流设计](./alpha-sense-like-deep-research-and-generative-grid-production-design.md)
- [官方 Deep Agents 文档](https://docs.langchain.com/oss/javascript/deepagents/overview)
- [LangGraph Checkpointers](https://docs.langchain.com/oss/javascript/langgraph/checkpointers)
- [LangSmith Tracing](https://docs.smith.langchain.com/observability)

---
title: "Deep Research 与 Generative Grid：任务拆解、Options 设计和双架构 POC"
date: 2026-12-26
description: "把 AlphaSense-like 金融研究的两种高算力工作流拆成产品选项、执行模式、Agent/Worker 架构、成本预算和证据质量门禁。"
tags: [AI, Finance, AlphaSense, Deep Research, Generative Grid, AWS, DuckDB, OpenAI, Architecture]
---

# Deep Research 与 Generative Grid：任务拆解、Options 设计和双架构 POC

> 更新日期：2026-12-26  
> 范围：基于 AWS S3 + DuckDB + OpenAI API 的 POC 设计。  
> 说明：本文的 Options、预算上限和架构是本方案的设计建议，不是 AlphaSense 对其内部实现的披露，也不是对其功能或性能的复刻承诺。

## 1. 为什么必须拆成两种不同的任务系统？
- **Deep Research 完整版本（研究请求 Options、方法论和业界实践）：** [金融 Deep Research：完整 Options、研究方法论与业界最佳实践](./alpha-sense-like-deep-research-industry-best-practices.md)。
- **Deep Research 方法目录与动态路由：** [金融 Deep Research：方法 Options、任务路由与执行策略目录](./alpha-sense-like-deep-research-method-options-and-routing.md)。该文档进一步区分 Task Archetype、Research Method、Retrieval Strategy、Analysis Operator 和 Execution Topology。
本篇保留 Deep Research 与 Generative Grid 的双任务总体设计。

- **Deep Research 方法实现系列：** [总索引](./deep-research-series/README.md)，深入 Method Registry、Task Router、Recipe Compiler、Runtime Executor 和评估体系。

- **Deep Research 方法实现系列：** [总索引](./deep-research-series/README.md)，深入 Method Registry、Task Router、Recipe Compiler、Runtime Executor 和评估体系。

上一份 POC 设计把 Deep Research 和 Generative Grid 作为两个重点能力。它们都可能大量调用模型，但计算形态根本不同：

- **Deep Research 是动态研究任务**：用户给一个开放式问题，Agent 先规划研究问题，再根据当前证据决定下一步搜索、计算、对比或寻找反证。任务路径不固定，停止条件也不固定。
- **Generative Grid 是批量矩阵任务**：用户给一组文档和一组固定问题，系统把每个问题应用到每份文档，生成一个可重复、可缓存、可重算的结果矩阵。任务规模可以在开始时估算。

这不是简单的“一个调用多次，另一个调用很多次”。

| 维度 | Deep Research | Generative Grid |
|---|---|---|
| 输入 | 开放式研究问题、实体、时间范围 | 文档集合 + 问题列 |
| 任务结构 | 动态 DAG，执行中不断发现子问题 | 确定的文档 × 问题矩阵 |
| 调度方式 | 规划后并行子任务，再根据缺口迭代 | Fan-out、排队、批量执行 |
| LLM 作用 | 规划、判断证据缺口、综合矛盾、写研究结论 | 在每份文档中定位证据并回答固定问题 |
| 代码 / DuckDB 作用 | 财务计算、比较、时间序列、精确统计 | 数字和精确计数优先由 SQL 完成 |
| 缓存粒度 | 研究子任务、检索结果、证据卡、指标结果 | 文档版本 × 问题版本 × 输出 Schema 的单元格 |
| 主要成本驱动 | 研究轮数、搜索量、上下文长度、综合推理 | 文档数 × 问题数、每格上下文、重试率 |
| 失败恢复 | 从 DAG checkpoint 恢复，重新执行受影响分支 | 只重试失败或失效的 cell |
| 最终工件 | Research Memo + Evidence Ledger + Run Log | Grid Matrix + Cell Evidence + Export |

### 产品机制的公开依据

AlphaSense 2026 年 11 月 10 日更新的 Deep Research 帮助说明称，该模式可能执行 50 到 100 次不同搜索，并经常引用 100 多个来源；它还提供逐步研究计划/执行日志，任务通常需要数分钟到数十分钟。这里的数字描述的是 AlphaSense 产品能力示例，不应被直接当成本 POC 的默认配置或 SLA。[AlphaSense Deep Research](https://help.alpha-sense.com/hc/en-us/articles/42391092171795-Deep-Research-Conduct-In-Depth-Multi-Step-Research-Autonomously)

AlphaSense 2026 年 8 月 21 日更新的 Generative Grid 说明了另一种结构：文档是行，每个自然语言 Prompt 是一列，同一列 Prompt 应用到每份文档；支持模板、文档筛选、自动纳入新文档和每个单元格的来源引用。其帮助文档还说明当前产品的 Grid 规模上限为 400 份文档、12 个 Prompt，并且结果按文档生成，而非直接按公司聚合。这是 AlphaSense 当时公布的产品限制，不是我们应该照搬的 POC 限制。[AlphaSense Generative Grid](https://help.alpha-sense.com/hc/en-us/articles/41680141048979-Leveraging-Generative-Grid)

因此，本方案的重点是：**Deep Research 优化探索效率和证据覆盖；Generative Grid 优化每个单元格的成本、可重算性和规模化调度。**

---

## 2. 共同基础：先建立可复用的 Evidence Service

两个系统不应该各自做一套文档解析、检索、Embedding 和引用定位。它们应共享同一套 Evidence Service。

### 2.1 共享数据模型

最少要有以下实体：

| 实体 | 核心字段 | 作用 |
|---|---|---|
| Document | document_id、issuer_id、source、published_at、version_hash、ACL | 原始文档版本与权限 |
| DocumentSection | section_id、document_id、section_path、page、char range | 原文结构和定位 |
| Chunk | chunk_id、section_id、text_hash、text、embedding_ref | 检索和模型上下文 |
| Evidence | evidence_id、document_version、chunk/span、quote、source_url | 可引用证据 |
| MetricFact | fact_id、issuer_id、metric_id、period、value、unit、basis、evidence_id | 可验证的财务事实 |
| MetricDefinition | metric_id、formula、unit、period_semantics、approval_version | 财务指标业务口径 |
| RetrievalTrace | query、filters、method、rank、selected_evidence_ids | 检索审计和评估 |

Document 版本、Chunk、Evidence 和 MetricFact 之间必须保留稳定引用。解析器、切块策略或 Embedding 模型版本改变时，旧证据不能悄悄指向新文本。

### 2.2 共用工具接口

Agent 只通过受限的领域工具访问数据：

- resolve_entity：统一公司名称、Ticker、CIK 和历史别名。
- search_documents：按关键词、语义、公司、日期、文档类型和 ACL 检索。
- read_evidence：读取 Evidence ID 对应的原文和相邻上下文。
- query_metric：调用经过审批的金融指标定义。
- compare_metrics：按公司、期间和口径比较指标。
- inspect_document：返回章节结构、文档类型和解析覆盖状态。
- validate_evidence：验证引用版本、原文 span 和权限。
- persist_artifact：保存研究计划、研究工件或 Grid 结果。

关键原则：**检索工具返回 Evidence ID；财务工具返回 Fact ID / SQL Trace ID；模型不能自行编造引用或计算证明。**

---

# Part I — Deep Research

## 3. Deep Research 的用户 Options 设计

不要把所有参数都暴露给分析师。界面应该让用户先选研究范围和研究深度，再由系统自动分配模型、搜索轮数和并发预算。高级参数可以放入 Advanced Settings。

### 3.1 推荐的用户选项

| 选项组 | 用户可选项 | 默认建议 |
|---|---|---|
| Research Template | Industry Primer、Company Deep Dive、Peer Comparison、Thesis Validation、Risk / Event Diligence | 按用户问题自动推荐 |
| Universe | 公司、Ticker、Watchlist、行业、主题、手动选择的文档集合 | 明确指定实体，不做全市场隐式扩展 |
| Time Range | 最近 4 / 8 / 12 个季度、自定义日期 | 最近 8 个季度 |
| Sources | SEC / 公司 IR / 新闻 / 已授权 Transcript / 内部资料 | SEC + 公司 IR |
| Research Depth | Focused、Standard、Exhaustive | Standard |
| Research Tracks | Revenue、Demand、Pricing、Guidance、Margins、CapEx、Risks、Competition 等 | 根据问题自动建议，可编辑 |
| Evidence Policy | Strict、Balanced | Strict |
| Output Format | Research Memo、Peer Matrix、Bull / Bear Case、Risk Register、Timeline | Research Memo |
| Model Policy | Economy、Balanced、Accuracy-first、Auto | Auto |
| Delivery | Interactive、Background Report | Background Report |

### 3.2 三种研究深度

下面的上限是建议用于 POC 的安全预算，不是 AlphaSense 的内部参数，也不是性能保证。

| Profile | Focused | Standard | Exhaustive |
|---|---:|---:|---:|
| 目标 | 快速回答一个明确问题 | 多角度研究和验证 | 行业研究、投资尽调、复杂争议 |
| 最大研究轮数 | 2 | 4 | 8 |
| 最大 Search Task | 12 | 30 | 60 |
| 最大唯一文档数 | 20 | 50 | 100 |
| 建议最大运行时间 | 5 分钟 | 15 分钟 | 30 分钟 |
| 研究计划 | 1 条主线 | 3–5 条子问题 | 多个并行 Track |
| 反证搜索 | 至少 1 次 | 每个重要 Claim | 每个重要 Claim + 交叉来源 |
| 最终输出 | 简报 | 研究 Memo | 完整研究报告 + Evidence Appendix |

Search Task 不等于一次 HTTP 请求。一个 Search Task 可以包含多个并行查询、检索策略和结果融合；预算控制还要单独统计 OpenAI 调用、DuckDB 查询、输入/输出 Token 和实际费用。

### 3.3 Evidence Policy

**Strict（默认）**

- 所有重要事实和数字都必须有引用。
- 对重要 Claim 要搜索反证。
- 没有证据就显示 Not Found / Insufficient Evidence。
- 区分 Reported Fact、Calculated Fact、Management Statement 和 Analyst Inference。
- 不允许用检索分数替代事实可信度。

**Balanced**

- 对背景性解释允许更灵活的综合。
- 仍要求所有关键事实、数字和结论有来源。
- 推断必须明确标记为推断，并说明假设和证据不足之处。

### 3.4 Model Policy

不要让用户直接选择某个不断变化的模型 ID。给用户的是能力档位，由后端 Model Registry 决定具体模型、推理级别和 API 参数。

| Profile | Planner | Query Expansion / Classification | Evidence Summary | Final Synthesis |
|---|---|---|---|---|
| Economy | 中等模型 | 低成本模型 | 低成本模型 | 中等模型 |
| Balanced | 强模型规划一次 | 低成本模型 | 中等模型 | 强模型 |
| Accuracy-first | 强推理模型 | 中等模型 | 中等 / 强模型 | 强推理模型 |
| Auto | 按任务难度升级 | 默认低成本 | 置信度不足时升级 | 仅复杂或矛盾时升级 |

实际原则：

- Entity Resolution、日期过滤、SQL 计算和简单去重不需要 LLM。
- Query Expansion、文档分类、相关性初筛可用低成本模型，或先用确定性规则。
- 多来源矛盾分析、证据不足判断和最终综合才值得调用强推理模型。
- 强模型调用应由明确的质量触发条件驱动，而不是每个 Search Task 都使用强模型。

### 3.5 Advanced Settings

高级设置提供成本和运行边界：

~~~json
{
  "research_mode": "standard",
  "max_search_tasks": 30,
  "max_unique_documents": 50,
  "max_tool_calls": 90,
  "max_rounds": 4,
  "max_wall_time_seconds": 900,
  "max_total_tokens": 80000,
  "max_estimated_cost_usd": null,
  "max_parallel_tracks": 4,
  "allow_external_web_search": false,
  "require_counter_evidence": true,
  "require_citations": true,
  "stop_when_coverage_satisfied": true,
  "model_policy": "auto"
}
~~~

其中成本上限由用户或组织管理员设置；如果没有设置，系统仍必须有默认 Token / Tool Call / Wall Time 上限。界面可以展示实时预算消耗，而不要要求普通用户理解 API 的所有参数。

## 4. Deep Research 的任务拆解

### 4.1 任务 DAG

一次研究不应该是无限循环的 Agent Tool Calling。更可靠的方式是：

1. **Normalize Request**：识别研究目标、公司、主题、期间、文档来源和输出要求。
2. **Plan Research**：把开放问题拆成可验证的子问题，并为每个子问题定义所需证据。
3. **Create Research DAG**：把子问题转换为独立 Track，记录优先级、依赖和预算。
4. **Parallel Evidence Retrieval**：每个 Track 执行关键词检索、Embedding 检索、实体扩展、文档读取和引用定位。
5. **Structured Analysis**：通过 DuckDB 查询财务事实、同业指标、季度差值、时间序列和分部数据。
6. **Claim Ledger**：将候选 Claim 与 Support Evidence、Counter Evidence、Metric Trace 关联。
7. **Gap Analysis**：检查未回答问题、证据冲突、来源覆盖和缺失指标。
8. **Targeted Follow-up**：仅对真实缺口进行补充搜索或计算，不重新运行已经完成的 Track。
9. **Synthesis**：生成 Executive Summary、Findings、Bull / Bear Case、风险、限制和未回答问题。
10. **Citation Validation**：检查每条重要 Claim 是否能定位到原始版本的精确 span。
11. **Publish Artifact**：保存报告、完整证据清单、检索轨迹、模型版本和成本记录。

### 4.2 DAG 的调度设计

推荐架构：**一个 Research Orchestrator + 有界 DAG + 无状态 Worker Pool**。

不要一开始就做多个可以无限相互委派的 Agent。

| 架构选项 | 优点 | 问题 | 结论 |
|---|---|---|---|
| A. 单 Agent 顺序 Tool Loop | 实现简单、调试容易 | 延迟高，状态和上下文容易累积 | 可用于最早期 Demo |
| B. 一个协调器 + 有界 DAG Worker | 并行检索、分支独立、可 checkpoint、预算可控 | 需要任务状态和调度器 | **推荐 POC** |
| C. 多 Agent 专家团队 | 可以按领域细分研究 | 搜索重复、Token 增长、冲突协调复杂 | 后续由评估结果决定 |

Orchestrator 只负责研究计划、DAG 状态、预算和最终综合。Search Worker、Metric Worker 和 Evidence Worker 不需要保留对话记忆；每个 Worker 的输入是明确的 Task Spec，输出是结构化结果和 Evidence ID。

### 4.3 Worker 设计

**Search Worker**

- 接收单个 Track 的关键词、实体、时间范围和来源过滤。
- 同时跑 BM25 与语义检索。
- 合并结果、去重、按文档版本聚合。
- 返回候选 Evidence ID 和检索轨迹。
- 不生成最终研究结论。

**Financial Worker**

- 只查询批准的 Metric Definition 和只读视图。
- 返回数值、单位、币种、期间、财报口径和源 Fact ID。
- SQL 由服务端模板/参数生成。
- 对无法比较的指标返回原因，不让模型补齐缺失数据。

**Evidence Worker**

- 根据 Evidence ID 读取原文和相邻上下文。
- 检查页码、章节、字符偏移和文档版本。
- 生成紧凑的 Evidence Card，供模型综合。

**Gap / Counter-Evidence Worker**

- 对尚无证据支持的 Claim 执行定向检索。
- 查找相反披露、后续修订和口径冲突。
- 不因为“没有找到反证”就自动把推断升级为事实。

### 4.4 预算和停止规则

每个 Research Run 应有一个 Budget Controller，至少维护：

- 已创建和完成的 Search Task 数；
- 唯一文档数、读取的 Evidence 数；
- OpenAI 请求次数、输入/输出 Token 和费用；
- DuckDB 查询次数、扫描数据量和执行时间；
- 每个 Track 的状态、重试数和剩余预算；
- 端到端运行时间和并发数。

建议停止条件：

- 必需子问题已经有足够覆盖；
- 每个重要 Claim 至少有可验证的支持证据；
- 重要冲突已经检查，或者明确标记无法解决；
- 连续几轮检索没有带来新的高质量证据；
- 达到 Token、Search、Tool Call、费用或时间上限。

达到预算上限时，报告应标为 PARTIAL / BUDGET_EXHAUSTED，列出未完成子问题，不得伪装成完整研究。

## 5. Deep Research 架构图

![Deep Research 有界研究 DAG 架构图](./deep-research-architecture.svg)

[查看可编辑 HTML 图源](./deep-research-architecture.html)

架构边界：

- 研究请求先经过 API、ACL 和 Budget Gate。
- Orchestrator 持有研究状态和 DAG；它不直接读取整个 S3 Bucket。
- Search Worker 和 DuckDB Worker 根据 Task Spec 读取版本化文档与 Parquet 数据。
- OpenAI Responses API 接收当前子任务和有限 Evidence Cards，使用 Function Calling 请求服务端执行工具。
- 最终 Claim 必须通过 Citation Validator，证据、计划、指标 Trace 和报告保存在 S3。

### 5.1 运行状态

~~~text
CREATED
  → SCOPING
  → PLANNING
  → SEARCHING
  → ANALYZING
  → GAP_CHECK
  → SYNTHESIZING
  → VALIDATING
  → COMPLETED

可终止或可恢复状态：
PAUSED / CANCELLED / BUDGET_EXHAUSTED / NEEDS_REVIEW / FAILED
~~~

状态放在 DynamoDB 等可靠的控制面存储中；S3 保存不可变的研究输入、证据工件和报告。SQS 负责任务交付，DLQ 记录反复失败的任务。S3 和 Worker 的重复事件处理必须幂等。

### 5.2 关键数据工件

每次 Research Run 应持久化：

- research_request.json：规范化请求和所有用户选项。
- research_plan.json：子问题、Track、依赖和预算。
- dag_state.json：每个 Task 的状态、输入 hash、重试和输出引用。
- evidence_ledger.parquet：Claim、Evidence、反证和 Metric Trace 关系。
- retrieval_trace.parquet：每次检索的 Query、Filter、Method、Rank。
- metric_trace.parquet：指标定义版本、SQL Trace、Fact ID 和结果。
- report.md / report.json：研究结论和结构化输出。
- usage.json：Token、API 调用、检索次数、耗时和估算成本。

---

# Part II — Generative Grid

## 6. Generative Grid 的用户 Options 设计

Generative Grid 的产品界面重点是 **行是什么、列问什么、结果是什么格式、运行多少规模、是否持续更新**。

### 6.1 Row Options：选择文档集合

文档是 Grid 的行单位，不是公司。公司名称、Ticker 和行业应作为文档元数据列展示。

| 选项 | 用户可选项 |
|---|---|
| Universe | 公司、Watchlist、行业、主题、投资组合 |
| Document Source | SEC Filings、Issuer IR、授权 Transcript、内部资料、上传文件 |
| Document Type | 10-K、10-Q、8-K、Earnings Release、Presentation、Call Transcript |
| Date Range | 最近 4 / 8 / 12 个季度、自定义区间 |
| Search Filters | Keyword、Topic、Section、语言、文件状态 |
| Selection | 所有匹配结果、手动勾选文档、保存的搜索 |
| Row Limit | 首轮预览、指定数量、按组织政策限制 |
| Company Context | 将 Company、Ticker、CIK、Fiscal Period 作为可见元数据列 |

### 6.2 Column Options：定义问题列

每一列是一个可重复的问题定义。不能只保存 Prompt 字符串，还要定义输出类型和校验方式。

| Column Type | 典型问题 | 输出 Schema | 优先执行方式 |
|---|---|---|---|
| Short Text | 管理层对需求趋势怎么描述？ | string + evidence IDs | LLM |
| Long Text | 总结本季度主要风险 | structured findings | LLM |
| Number / KPI | 本季度 Revenue 是多少？ | number + unit + currency + period | DuckDB / Fact API |
| Percentage | 毛利率 / 同比变化 | numeric + basis + formula | DuckDB |
| Enum | 需求是 Improving / Stable / Weakening？ | enum + evidence | LLM + 规则校验 |
| Date | 指引发布日期或合同到期日 | ISO date + evidence | LLM Extract + validator |
| Exact Quote | 管理层关于 CapEx 的原话 | quote + span + speaker | Retrieval |
| Not Disclosed Check | 文件是否披露某项信息？ | boolean / missing reason | Retrieval + LLM |

AlphaSense 自己的 Grid 文档支持 Text / Numerical 输出类型和自然语言 Prompt，并提供格式指令。我们可以在此基础上进一步做严格的 JSON Schema、数值单位和来源定位约束。[AlphaSense Grid Prompt 设置](https://help.alpha-sense.com/hc/en-us/articles/41680141048979-Leveraging-Generative-Grid)

**精确计数不应该交给 LLM。** AlphaSense 帮助文档也明确提到 Grid 不适合某些 Count 类任务。我们的系统可以直接用 DuckDB FTS、SQL COUNT 和去重逻辑，给模型提供确定结果或完全绕开模型。

### 6.3 Grid Run Options

| 选项 | 可选值 | 默认建议 |
|---|---|---|
| Execution Mode | Preview、Interactive、Batch、Scheduled | Preview |
| Inference Strategy | Per Cell、Per Document、Hybrid | Hybrid |
| Model Profile | Economy、Balanced、Accuracy-first | Economy for extraction |
| Evidence Strictness | Citation Required、Quote Required、Allow Inference | Citation Required |
| Retry Policy | None、Retry Failed Cells、Retry Low Confidence | Retry Failed Cells |
| Cache Policy | Reuse Valid Cells、Force Selected Columns、Full Refresh | Reuse Valid Cells |
| Automation | Manual Snapshot、Auto Add New Documents | Manual Snapshot |
| Export | CSV、JSON、Markdown Table | CSV + Evidence JSON |

### 6.4 建议的 POC 规模

第一轮不要追求 AlphaSense 公布的 400 Documents × 12 Prompts 上限。

推荐先用：

- 20–50 份文档；
- 每个 Grid 4–6 个问题列；
- 先选择一个行业或一个组合；
- 至少覆盖 2–4 个报告期间；
- 每个 cell 都保存独立 evidence IDs 和 missing reason。

例如，50 份文档 × 6 个问题 = 300 个逻辑单元格。这个数字用于设计任务队列和成本模型，不代表一定产生 300 次模型调用。

## 7. Generative Grid 的推理执行策略

这是决定 Grid Token 成本的核心架构选型。

### 7.1 三种方案比较

| 策略 | 工作方式 | 优点 | 缺点 |
|---|---|---|---|
| A. Per Cell | 每个 Document × Prompt 单独调用模型 | 隔离好、单格重试简单、问题上下文独立 | 每格重复输入文档上下文，调用数量最大 |
| B. Per Document | 一份文档一次请求，要求模型回答所有问题 | 复用文档上下文，API 请求数少 | Prompt 过多会使上下文和输出膨胀，一个请求失败影响整行 |
| C. Hybrid | 先生成文档 Evidence Pack，再将问题按类型分组执行 | 复用证据、避免重复解析、按组重试、数值走 SQL | 需要 Evidence Pack 和 Prompt Group 的版本管理 |

**推荐 C：Hybrid。**

它不是简单把多个问题塞进一个 Prompt，而是分成两个独立阶段：

**阶段 A：Document Preparation（每份文档一次）**

- 识别文档类型、公司、期间、章节和解析覆盖；
- 生成 Section Map；
- 抽取基础实体和财务事实候选；
- 生成短摘要和主题索引；
- 建立 Evidence Span / Chunk 引用；
- 生成 Document Evidence Pack，并保存到 S3。

**阶段 B：Question Execution（每个问题组执行）**

- 根据每列的问题类型决定执行路径；
- 数值和精确统计走 DuckDB / Metric API；
- 文本、主题、风险和管理层表述走 Evidence Retrieval + LLM；
- 将相关 Prompt 分组，尽量复用相同的 Evidence Pack；
- 每个逻辑 cell 独立保存结果和 Evidence IDs；
- 若某列 Prompt 变化，只重新执行受影响的列，不必重建所有文档。

### 7.2 Prompt Group 如何分组？

示例 Grid 有六列：

1. Revenue / Gross Margin；
2. Management Guidance；
3. Demand Trend；
4. Pricing Pressure；
5. Inventory / Backlog；
6. New Risks。

可以按执行类型分成三个 Group：

| Group | 问题 | 执行 |
|---|---|---|
| Financial Facts | Revenue / Gross Margin | DuckDB + Metric Definitions |
| Management Commentary | Guidance / Demand / Pricing | 一组共享文档上下文的 LLM 调用 |
| Operational & Risk | Inventory / Backlog / New Risks | 另一组 LLM 调用 + 证据验证 |

如果某个问题需要特别长的证据上下文，或质量验证要求很严格，可以单独拆成一个 Group。Grouped Call 是调度优化，不代表多个 cell 共享同一条证据结论。

### 7.3 每个 Cell 都必须是独立工件

建议 Grid Cell 的数据结构：

~~~json
{
  "cell_id": "run_001:doc_123:column_demand",
  "run_id": "run_001",
  "document_id": "doc_123",
  "document_version": "sha256:...",
  "column_id": "column_demand",
  "prompt_version": "v3",
  "output_schema_version": "v2",
  "status": "COMPLETED",
  "answer": {
    "value": "Weakening",
    "explanation": "管理层提到客户推迟部分订单",
    "claim_type": "management_statement"
  },
  "evidence_ids": ["ev_001", "ev_002"],
  "missing_reason": null,
  "model_policy": "economy",
  "model_version": "resolved-by-model-registry",
  "usage": {
    "input_tokens": 0,
    "output_tokens": 0
  }
}
~~~

不要只存最终 Grid CSV。CSV 是导出视图，权威记录应该是带版本的 Cell JSON / Parquet 和 Evidence 关系。

### 7.4 Cell 状态语义

必须区分不同的空值原因：

- ANSWERED：找到足够证据并回答。
- NOT_DISCLOSED：文件中没有披露该信息。
- NOT_APPLICABLE：问题不适用于该文档。
- INSUFFICIENT_EVIDENCE：有相关内容，但不足以形成可靠答案。
- AMBIGUOUS：有多个冲突口径，无法自动判断。
- NEEDS_REVIEW：需要人工判断。
- FAILED：工具、API 或解析失败。
- BUDGET_SKIPPED：预算或用户范围导致未执行。

不要把这些状态统一写成空字符串，也不要将 NOT_DISCLOSED 等同于零。

## 8. Generative Grid 架构图

![Generative Grid 文档问题矩阵架构图](./generative-grid-architecture.svg)

[查看可编辑 HTML 图源](./generative-grid-architecture.html)

### 8.1 核心服务分工

| 组件 | 职责 |
|---|---|
| Grid Workbench | 创建模板、文档行、Prompt 列、显示进度和引用 |
| Universe + Grid Spec | 解析文档范围、来源、日期、ACL 和列定义 |
| Run / Cell Manifest | 展开 Document × Prompt，生成 cell_id、版本和 cache key |
| SQS Scheduler | 控制并发、限流、重试和 DLQ |
| Evidence Pack Worker | 复用文档解析结果，按问题检索原文和引用 |
| DuckDB Metric Worker | 执行指标查询、精确计数和数值校验 |
| OpenAI API | 对文本和综合类问题执行 Responses；大规模离线任务使用 Batch |
| Citation / Schema Validator | 验证输出、缺失状态和证据定位 |
| S3 | 保存原文、Evidence Pack、Cell Result、Grid Snapshot 和导出工件 |

DynamoDB 适合保存 Grid Run、Cell 状态、幂等键、重试次数和 Batch Job 状态。S3 保存较大的持久工件。DuckDB Worker 按只读数据快照或自己的本地临时实例读取 Parquet，不能让多个 Fargate Worker 并发写同一个共享 DuckDB 文件。

### 8.2 Batch API 与实时调用如何选择？

**Interactive：** 小规模预览、单列重跑、用户正在等待的任务，使用在线 Responses API。

**Batch：** 大批量文档分类、抽取、Embedding 或 Grid 单元格处理，使用 OpenAI Batch API。当前官方 Batch 文档说明其适合非实时任务，支持 Responses 和 Embeddings 请求，提供比同步调用低 50% 的价格，并采用 24 小时完成窗口。因此它适合后台批量处理，不适合需要立即返回的交互请求。[OpenAI Batch API](https://developers.openai.com/api/docs/guides/batch)

**Scheduled：** Grid Automation 不应每次全量重新运行。新文档到达后，只增加新文档对应的 Row / Cells；Prompt 版本变化只使对应 Column 失效；文档版本变化只使受影响的 Document Row 失效。

### 8.3 Cache Key 与增量重算

建议一个 Cell 的 Cache Key 至少包含：

~~~text
hash(
  document_version
  + parser_version
  + chunker_version
  + retrieval_config_version
  + prompt_version
  + output_schema_version
  + metric_definition_version
  + resolved_model_policy_version
)
~~~

如果 Prompt、文档版本或输出 Schema 变化，重新计算对应 Cell；其他 Cell 保留。

缓存不是“相同公司名称就复用”。文档、期间、来源、权限和问题定义不同，都可能改变结果。

### 8.4 幂等和失败恢复

- Grid Run 创建后生成稳定 run_id。
- 每个 Document × Column 生成稳定 cell_id。
- Worker 接收重复消息时先检查 cell 状态和 cache key。
- 完成的 Cell 不再次调用模型，除非用户明确 Force Refresh。
- API 失败或速率限制只重试当前 Group / Cell。
- 多次失败进入 DLQ，显示明确错误。
- 结果先写 S3，再更新 DynamoDB 状态，防止只更新状态但没有结果工件。

S3 Event Notifications 是至少一次投递，而不是严格 exactly-once；事件触发的自动 Grid 更新必须以 object version / document hash / grid spec version 做去重和幂等。[Amazon S3 Event Notifications](https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html)

---

## 9. 两种任务如何分配模型与 Token？

最重要的原则是：**LLM 只处理需要理解和综合的部分；可以确定性完成的工作全部交给代码、SQL 和索引。**

### 9.1 任务分层

| 工作 | Deep Research | Generative Grid | 推荐执行 |
|---|---|---|---|
| Entity / Ticker 匹配 | 需要 | 需要 | Alias table + 规则 |
| 文档筛选 | 需要 | 需要 | SQL / Metadata filter |
| 文档解析 | 复用 | 复用 | Parser Worker |
| Embedding | 检索时使用 | 预处理复用 | OpenAI Embeddings + cache |
| BM25 | 多轮搜索 | 单元格证据检索 | DuckDB FTS |
| 财务事实和指标 | 多轮查询 | 数值列直接查询 | DuckDB |
| 文本抽取 | 重点证据抽取 | 单元格答案 | 低成本模型 |
| Query Planning | 动态研究计划 | 通常不需要 | Deep Research 强模型 / Grid 规则模板 |
| 矛盾分析 | 核心任务 | 仅少量疑难 Cell | 强模型升级 |
| 最终综合 | 完整研究 Memo | 单格输出 + 可选跨列总结 | 强模型 / 受控 Schema |

### 9.2 动态升级而不是固定使用强模型

例如 Grid 的 Demand Trend 列：

1. 低成本模型从 Evidence Pack 抽取管理层相关陈述。
2. 规则检查是否存在明确的需求变化、期间和公司主体。
3. 如果证据冲突、引用不一致或置信度低，升级到更强模型。
4. 强模型只处理有问题的 Cell，不重做整张 Grid。

Deep Research 同理：强模型用于计划和最终综合；低成本模型用于 Query Expansion 和简单证据摘要；DuckDB 和检索代码负责事实查找和计算。

### 9.3 成本模型

Deep Research：

~~~text
Research Cost
  = Query Planning Calls
  + Search / Rerank / Embedding
  + Evidence Expansion
  + Metric Queries
  + Gap-Closure Calls
  + Final Synthesis
  + Citation Validation
~~~

重点是减少无效迭代、重复读取和重复传入上下文。

Generative Grid：

~~~text
Logical Cells = Document Count × Prompt Count

Grid Cost
  = Document Preparation
  + Evidence Retrieval
  + Grouped Inference
  + Validation / Retry
  + Embedding / Storage
~~~

Per Cell 会倾向于让模型重复看到相同文档上下文；Per Document 会降低重复输入，但可能让输出变得太长；Hybrid 通过共享 Evidence Pack 和分组问题平衡输入 Token、上下文长度和重试成本。

不能仅用 API 请求数代表成本。实际还要记录输入 Token、输出 Token、Reasoning Token（当模型/接口提供此计量时）、Embedding 数量、Cache Hit Rate 和重试 Token。

---

## 10. Options 的产品界面应该怎么做？

两者都应该分成“普通设置”和“高级设置”，但 UI 的重点不同。

### Deep Research：先问清问题，再选择研究深度

普通设置：

1. Research Question
2. Company / Industry / Theme
3. Date Range
4. Sources
5. Research Depth
6. Output Format

高级设置：

- Evidence Strictness
- Include Counter-Evidence
- Max Search Tasks
- Max Documents
- Max Runtime / Cost
- Model Policy
- External Web Search
- Parallel Tracks

界面应该在提交前显示一份自动生成的 Research Plan Preview，用户可以删减不相关的 Track。不要把所有细节都交给 Agent 黑盒决定。

### Generative Grid：先定义行和列，再显示预计工作量

普通设置：

1. Document Universe
2. Date Range / Source Filter
3. Prompt Template
4. Add / Edit Columns
5. Output Type
6. Preview Sample
7. Run / Schedule

高级设置：

- Per Cell / Per Document / Hybrid
- Evidence Requirements
- Model Policy
- Batch / Interactive
- Max Concurrent Groups
- Retry Policy
- Cache Policy
- Row / Column Limits
- Automation Rules

提交前显示：

- 文档数 N；
- 问题列数 Q；
- 逻辑 Cell 数 N × Q；
- 可复用的 Document Evidence Pack 数量；
- 预估 LLM Group 数；
- 本次真正需要重新运行的 Cell 数；
- 预计 Token / API 成本区间（由历史用量估算，不保证固定值）。

**Grid Preview 是降成本的关键产品机制。** 用户先选 3 份文档、2 个问题，看答案、引用和输出格式是否符合预期，再扩大到完整 Universe。

---

## 11. 推荐实施顺序

虽然 Deep Research 的单次任务更复杂，但不建议先做复杂的研究 Agent。应先建立可复用的 Evidence Service，再通过 Grid 验证大量可重复任务。

| 阶段 | 工作 | 交付 |
|---|---|---|
| P0 | 统一 Document / Chunk / Evidence / Metric Schema | 可追溯数据底座 |
| P1 | Grid Spec、Cell Manifest、Evidence Pack | 文档 × Prompt 的确定性执行 |
| P2 | DuckDB 指标列、Hybrid Inference、Cell Cache | 低成本 Grid |
| P3 | SQS、DynamoDB、Batch API、增量重算 | 可扩展 Grid Job System |
| P4 | Deep Research Planner、DAG、Budget Controller | 动态研究执行 |
| P5 | Gap Analysis、Counter-Evidence、Citation Gate | 可审计的 Deep Research 报告 |
| P6 | 统一 Usage / Evaluation / Model Router | 两种工作流的成本和质量控制 |

### 11.1 POC 验收指标

以下是建议的目标门槛，不是当前系统已达到的结果：

**Deep Research**

- 研究计划中的必答子问题有明确完成状态。
- 100% 的关键数字来自批准的 Fact / Metric Trace。
- 关键 Claim 必须能追溯到正确文档版本和原文 span。
- 反证搜索有执行记录；没有找到反证不意味着证明了结论。
- Budget Exhausted 时能保留部分报告和未完成项。
- 同一 Run 可以从 checkpoint 重启，而不重复执行已完成的昂贵任务。

**Generative Grid**

- 每个 cell 都具有独立 status、answer、evidence IDs 和 prompt version。
- 用户只修改某一列时，不重新计算无关列。
- 相同文档版本和 Prompt 版本的有效 Cell 命中缓存。
- 数字、单位、币种和期间经过确定性校验。
- 没有披露、没有找到、无关、证据不足和执行失败能分别表示。
- 失败重试不会重复计费已完成的 Cell。
- 批量完成后的 CSV 与底层 Cell JSON / Evidence 一致。

### 11.2 建议的第一组测试

使用 10 家公司、最近 4 个季度公开披露，先建立约 40 份文档的演示集合。

Grid 模板：

- Revenue / Gross Margin；
- Management Guidance；
- Demand Trend；
- Pricing Pressure；
- Inventory / Backlog；
- New Risks。

用 Grid 验证证据提取和每格引用的准确性后，再让 Deep Research 使用相同的数据和工具回答：

> 过去四个季度，这一行业的需求趋势是否发生转折？比较公司间披露差异、财务事实和管理层指引，并提供支持与反对证据。

这能验证两个任务共享底座的实际价值，而不是分别建设两个独立系统。

---

## 12. 最终架构决策

| 决策项 | Deep Research | Generative Grid |
|---|---|---|
| 核心执行结构 | 单协调 Agent + bounded DAG | Matrix Manifest + bounded fan-out |
| LLM 主任务 | 研究规划、证据缺口判断、综合 | 结构化文本抽取和单元格回答 |
| 代码主任务 | 检索、指标查询、证据校验 | Cell 展开、指标查询、缓存、重试 |
| 模型策略 | 强模型用于计划和综合，其他阶段按需降档 | 默认低成本，疑难 Cell 升级 |
| 调度 | SQS + DAG 状态 | SQS + Cell Manifest |
| 状态存储 | DynamoDB Run / Task | DynamoDB Run / Cell |
| 持久工件 | S3 Research Plan / Evidence / Report | S3 Evidence Pack / Cell Result / Grid Snapshot |
| 大批量模型执行 | 可选 Batch 做离线准备 | Batch 是主要的离线执行路径之一 |
| 关键优化 | 少做无效搜索和重复研究 | 共享文档证据、分组调用、选择性重算 |

**最终建议：把 Generative Grid 做成高复用、低成本、可批量执行的 Document Intelligence Engine；把 Deep Research 做成能调用这个 Engine 的动态研究协调器。**

这样 Deep Research 不需要重新读取每份财报，也不需要重复抽取所有 KPI；Grid 也不需要知道用户最终想形成什么研究结论。两者只共享 Evidence Service、Metric Service、Search Tool、Model Router 和 Citation Validator。

这比做两个独立的 Agent 更容易控制 Token 成本，也更容易建立稳定的金融研究质量门禁。

## 参考资料

### AlphaSense 产品机制

1. [Deep Research：多阶段研究、搜索和研究日志](https://help.alpha-sense.com/hc/en-us/articles/42391092171795-Deep-Research-Conduct-In-Depth-Multi-Step-Research-Autonomously)
2. [Generative Grid：文档行、Prompt 列、自动更新、单元格引用和产品边界](https://help.alpha-sense.com/hc/en-us/articles/41680141048979-Leveraging-Generative-Grid)

### OpenAI API

3. [Responses API Overview](https://developers.openai.com/api/reference/responses/overview)
4. [Function Calling：工具调用流程和调用预算](https://developers.openai.com/api/docs/guides/function-calling)
5. [Structured Outputs：JSON Schema 约束](https://developers.openai.com/api/docs/guides/structured-outputs)
6. [Batch API：离线批量处理、50% 折扣和 24 小时窗口](https://developers.openai.com/api/docs/guides/batch)

### AWS / DuckDB

7. [Amazon S3 Event Notifications：至少一次事件投递](https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html)
8. [DuckDB Full-Text Search](https://duckdb.org/docs/current/core_extensions/full_text_search)
9. [DuckDB S3 Parquet Import](https://duckdb.org/docs/current/guides/network_cloud_storage/s3_import)

### 仓库内关联设计

10. [S3 + DuckDB + OpenAI 金融洞察 POC 总体设计](./alpha-sense-like-financial-insights-poc.md)
11. [Deep Research 架构图 SVG](./deep-research-architecture.svg) / [HTML](./deep-research-architecture.html)
12. [Generative Grid 架构图 SVG](./generative-grid-architecture.svg) / [HTML](./generative-grid-architecture.html)

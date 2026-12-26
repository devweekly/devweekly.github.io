---
title: "金融 Deep Research：方法 Options、任务路由与执行策略目录"
date: 2026-12-26
description: "定义任务类型、研究方法、检索策略、Agent 拓扑、分析算子、停止条件和动态路由规则，避免所有研究问题使用同一套 Deep Research 流程。"
tags: [AI, Deep Research, Finance, Agents, Research Methods, Routing, OpenAI, Google, Anthropic]
---

# 金融 Deep Research：方法 Options、任务路由与执行策略目录

> 本文是 [金融 Deep Research：完整 Options、研究方法论与业界最佳实践](./alpha-sense-like-deep-research-industry-best-practices.md) 的方法路由扩展。  
> 研究对象：S3 + DuckDB + OpenAI API 的 AlphaSense-like 金融研究系统。  
> 更新基准：2026-12-26。  
> 原则：不把一种 Agent Prompt、一个固定 DAG 或一个 Multi-agent 模板当作通用 Deep Research。系统应根据任务的结构、数据、证据要求和风险，组合不同的研究方法。

---

> **系列文章总索引：** [Deep Research 方法与实现系列](./deep-research-series/README.md)。本篇保留完整 Options / Method Catalog；Registry、Router、Compiler、Executor、金融 Recipe 和 Evals 分别拆到专题文章深入说明。

> **当前 POC 框架决策（2026-12-26）：** 方法目录用于研究和选择策略，不要求一次性实现全部任务、Workflow 或 Retrieval。POC 采用 [LangChain Deep Agents](https://docs.langchain.com/oss/javascript/deepagents/overview)，由 Method Catalog / Skills 表达研究方法，由 Supervisor 进行方法选择；当前不开发独立 Registry 服务、Recipe Compiler 或 Runtime。各类 Option 是否值得实现，由小型对照实验决定。详见 [系列总索引](./deep-research-series/README.md)。

## 0. 核心结论：Research Runtime 统一，Research Method 不统一

Research Runtime 负责状态、预算、权限、Checkpoint、事件、审批、Trace、结果版本和恢复；它不应规定所有问题必须走同一条方法流程。

现有主设计中的 Options 已经覆盖：
- 研究 Template / Objective；
- 实体、时间、来源、授权和检索范围；
- Finance Methodology；
- Depth、Autonomy、Execution Mode；
- Evidence Policy、Model Policy 和 Output；
- Pause / Resume / Steering / Report Manifest。

但这仍然不够。缺少的不是更多表单字段，而是**把用户任务映射到可执行方法组合的 Method Portfolio + Task Router**。当前 Options 更偏向“研究请求配置”，没有把下面这些决策完整建模：

1. 任务究竟是事实查询、定量计算、纵向变化、比较、穷尽搜集、多跳调查、假设检验、预测、估值，还是持续监控？
2. 应采用固定流程、顺序链、并行扇出、Map-Reduce、动态 Orchestrator-Worker、独立多路径验证，还是人机协同？
3. 检索应优先精确率、召回率、来源多样性、时间覆盖、实体完整性，还是多跳依赖关系？
4. 研究是由代码、数据库、传统检索、LLM、多个独立模型，还是人类分析师主导？
5. 什么证据足以结束？什么时候应扩大范围、切换方法、增加反方研究、停止或交付部分结果？

**不要让 Router 只在 Single Agent / Multi-agent 之间二选一。** 实际上应该选择一个可组合的 Method Recipe：

\[
\text{Recipe} =
\text{Task Shape}
\times \text{Decomposition}
\times \text{Retrieval}
\times \text{Analysis}
\times \text{Verification}
\times \text{Topology}
\times \text{Stop Policy}
\]

其中每一项都可以独立选择，再组合成一个经过校验的 ResearchPlan。研究过程中的新证据可以触发局部改路由，而不是推倒整个 Run 重来。

### 0.1 五个容易混淆的概念

| 概念 | 定义 | 示例 | 是否由用户直接选择 |
|---|---|---|---|
| Research Template | 报告 / 工作流骨架 | Company Deep Dive、Earnings Review | 通常可选 |
| Task Archetype | 问题的信息结构和答案性质 | 多实体比较、时间序列、穷尽发现、多跳因果 | 用户描述；Router 识别 |
| Research Method | 获取和推导答案的认识论方法 | 假设检验、来源三角验证、方差桥接、事件链调查 | 用户可指定；Router 默认选择 |
| Execution Topology | 模型、工具和 Worker 如何组织 | Sequential、Fan-out/Fan-in、Map-Reduce、Orchestrator-Workers | 通常由系统选择 |
| Runtime Policy | 如何控制执行和治理 | Budget、Checkpoint、ACL、Stop Rule、HITL | 用户和管理员共同约束 |

例子：Earnings Review 是 Template；“本季度收入低于预期的原因是什么”是一个多因素归因任务；应采用 Actual-vs-Consensus + Segment / Price / Volume / Mix 分解 + 管理层表述比较 + 反证检查；执行上可以用固定数据流水线加少量并行文档分析 Worker。它们的 Template 相同，执行方法却不同。

### 0.2 设计原则

- Research Template 不等于 Research Method。
- Task Archetype 不等于 Agent Role。
- Execution Topology 不等于研究质量。
- Multi-agent 是一种可选拓扑，不是 Deep Research 的定义。
- Tool / Provider 能力不应反过来限制任务方法；没有 Subagent 工具时，Orchestrator 仍能执行相同的独立 Track。
- 一个任务可以组合多种方法；一个 Run 中也可以对不同 Track 采用不同拓扑。
- 运行时状态、Evidence、Metric Trace 和权限由应用掌握；模型负责提出研究路线和语义判断，不负责成为事实数据库。

---

# Part I — Task Archetype Options：任务类型目录

## 1. 任务类型必须成为第一层路由依据

Router 不应该从用户问题中直接猜一个 Agent 角色，而要先识别问题的结构。一个请求可以同时包含多个 Task Archetype，并给每个 Archetype 分配子任务和方法。

| ID | Task Archetype | 典型问题 | 主要数据与方法 | 默认执行倾向 |
|---|---|---|---|---|
| T01 | Direct Fact Lookup | 某公司 FY2025 收入是多少？ | 已知指标、单一原始来源、直接引用 | 单次检索 / SQL |
| T02 | Document / Corpus Q&A | 这 20 份财报提到哪些库存风险？ | 封闭资料集、章节检索、结构化抽取 | Retrieval + Map-Reduce |
| T03 | Structured Metric Analysis | 毛利率为什么下降？ | 财务事实、Metric Definition、SQL、Variance Bridge | Compute-first |
| T04 | Multi-period Trend | 过去 8 个季度订单和利润率如何变化？ | Point-in-time Fact、时间序列、披露变化 | 时间序列流程 + 增量检索 |
| T05 | Multi-entity Comparison | 比较 10 家半导体设备公司 | Entity Resolution、Peer Normalization、统一指标 | Fan-out / Map-Reduce |
| T06 | Broad Discovery / Landscape | 某个新兴技术有哪些公司和产业链环节？ | 宽范围发现、主题聚类、关系扩展 | Broad-to-Narrow + Dynamic Research |
| T07 | Exhaustive Enumeration | 找出所有满足条件的公司/事件/披露 | 高召回检索、来源覆盖、实体去重 | Recall-first Search + Coverage Audit |
| T08 | Multi-hop Investigation | 哪些客户资本开支变化导致供应商订单下滑？ | 实体关系、多阶段依赖检索、证据链 | Dependency Graph / Sequential Chain |
| T09 | Temporal / Event Investigation | 某次并购事件从传闻到交割发生了什么？ | 事件时间线、版本、公告、监管记录 | Event Timeline + Source Triangulation |
| T10 | Hypothesis / Thesis Validation | “AI CapEx 见顶”是否成立？ | 多个假设、支持/反对证据、证伪信号 | Competing Hypotheses + Skeptic |
| T11 | Causal / Driver Analysis | 本季度毛利率下降的核心驱动是什么？ | Driver Tree、分部/产品/地区数据、方差分解 | Compute-first + Causal Evidence |
| T12 | Forecasting | 未来四季度收入/利润的情景区间？ | Point-in-Time 数据、历史误差、模型假设 | Forecast Workflow + Scenario |
| T13 | Valuation / Credit Assessment | 估值区间和偿债风险如何？ | 财务数据、市场数据、估值/信用工具 | Deterministic Model + Assumption Research |
| T14 | Due Diligence / Risk Review | 该公司有哪些重大运营、治理或财务风险？ | 多来源、风险分类、反证和人工复核 | Bounded Multi-track + Human Gate |
| T15 | Regulatory / Policy Research | 新规会怎样影响某类金融机构？ | 原始法规、适用时间、主体范围、条款比较 | Authority-first + Temporal Legal Analysis |
| T16 | Monitoring / Delta Update | 上次研究后发生了什么变化？ | 新文件、版本差异、Claim 依赖关系 | Event-driven Incremental Re-run |
| T17 | Research Planning / Question Discovery | 这个主题应该继续研究哪些问题？ | Landscape Scan、Issue Tree、Knowledge Gap | Exploratory Discovery + Analyst Steering |
| T18 | Forecast / Event Backtest | 历史类似事件后指标如何变化？ | 冻结历史快照、样本匹配、回测 | Point-in-Time Data + Code |
| T19 | Reconciliation / Consistency | 公司披露、XBRL、数据商的数值为什么不一致？ | 期间/单位/币种/版本/口径核对 | Deterministic Reconciliation |
| T20 | Research Artifact Generation | 将已有研究生成 Memo、表格、模型或简报 | 已验证 Claims、Evidence、Metric Trace | Deterministic Renderer + Review |

### 1.1 一个请求可以有多个 Task Archetype

例如：

> 比较 10 家半导体设备公司最近 8 个季度的收入和毛利率，判断行业需求是否转弱，并评估这一变化对未来估值的影响。

Router 应拆为：

- T05 Multi-entity Comparison：10 家公司可比指标。
- T04 Multi-period Trend：最近 8 个季度变化。
- T11 Causal / Driver Analysis：需求、产品组合、价格和利用率等驱动。
- T10 Hypothesis Validation：需求转弱这个命题及反证。
- T12 Forecasting：未来收入和毛利率情景。
- T13 Valuation：把情景映射到估值敏感性。

这些任务之间存在依赖关系，但不是所有工作都必须顺序执行。财务历史数据整理可以并行；预测必须等待历史基线和关键假设；最终综合必须等待证据和计算完成。

### 1.2 任务分类的输入特征

Router 需要从 RequestSpec 和轻量预分析中得到以下特征，而不是只看 Prompt 长度：

| Feature | 可选值 / 表达 | 影响的路由决策 |
|---|---|---|
| Answer Shape | Scalar、List、Table、Timeline、Explanation、Decision Support、Forecast、Artifact | 输出合同和完整性定义 |
| Scope Cardinality | Single / Few / Many / Unknown Entities | 是否分片、并行和 Map-Reduce |
| Dependency Depth | None、Linear、Multi-hop、Dynamic / Unknown | Sequential、DAG 或 Dynamic Orchestrator |
| Search Space | Closed Corpus、Known Sources、Open Web、Mixed | 检索和来源发现方式 |
| Source Heterogeneity | Single Source、Same Family、Multi-source、Private + Public | 来源路由和交叉验证 |
| Novelty | Known / Emerging / Unfamiliar | 是否先做 Landscape Scan |
| Exhaustiveness | Precision-first、Balanced、Recall-first、Exhaustive | 召回、去重和停止策略 |
| Quantitative Share | Low / Medium / High | Compute-first 或 Narrative-first |
| Time Sensitivity | Static、Recent、Live、Point-in-Time | 数据快照、时效性和未来信息泄漏保护 |
| Evidence Stakes | Exploratory、Research、Investment / Credit / Compliance | Evidence Policy 和人审强度 |
| Contradiction Likelihood | Low / Medium / High | 独立搜索和 Skeptic |
| Reproducibility | Low / Medium / Strict | 固定语料快照、模型版本、SQL Trace |
| Time / Cost Constraint | Interactive、Standard、Long-running、Batch | 同步、后台、批处理或延迟档位 |
| User Control | Auto、Plan Approval、Stage Approval、Track Approval | 交互和 Human-in-the-loop |

这些值应由规则、用户配置和模型分类共同生成；所有推断性字段都保留来源和置信信息。用户明确指定的范围和硬约束优先于模型推断。

---

# Part II — Research Method Options：研究方法与检索策略目录

## 2. Decomposition / Workflow Methods：问题如何被组织

这些是工作流模式，不代表 Agent 数量。系统可以在一个 Run 里组合多种模式。

| Method ID | 方法 | 适用条件 | 执行方式 | 主要风险 |
|---|---|---|---|---|
| W01 | Single-step Retrieval | 单一事实、低复杂度问题 | 检索一次，校验直接证据，回答 | 不应过度调用 Deep Research |
| W02 | Fixed Sequential Chain | 步骤有明确依赖、次序稳定 | A → B → C，每步输出 Schema | 前一步失败会影响后续 |
| W03 | Rule / Intent Router | 问题属于不同方法类别 | 分类后进入不同子流程 | 分类错误，需要 fallback |
| W04 | Fixed Fan-out / Fan-in | 已知且互相独立的子问题 | 并行分派，统一收敛 | 分工重叠、覆盖不均 |
| W05 | Dynamic Orchestrator-Workers | 研究路径事先无法完全确定 | Coordinator 动态创建、补充、终止 Track | Token、协调和不确定性成本 |
| W06 | Map-Reduce | 大批量文档/公司/问题，可按单元独立处理 | Map 抽取 → Reduce 比较/聚合 | 跨文档关联在 Map 阶段可能丢失 |
| W07 | Dependency DAG | Track 之间有部分依赖、可并行 | DAG 节点按依赖解锁 | 状态、重试和版本复杂 |
| W08 | Hierarchical Decomposition | 大问题需分层拆解 | Research Lead → Domain Lead → Worker | 层级过深造成上下文/预算膨胀 |
| W09 | Multi-hop Chain | 后续查询由前一步发现决定 | 发现 A → 推导实体 B → 查询 B → 验证链条 | 早期错误会沿链传播 |
| W10 | Evaluator-Optimizer | 存在明确可检查标准，且反馈能改善输出 | Generate → Evaluate → Revise | 没有明确标准时会空转 |
| W11 | Independent Hypothesis Tracks | 结论有多种合理解释 | 不同 Track 分别研究互斥解释 | 需统一证据和假设口径 |
| W12 | Adversarial / Red-Team | 高风险、强假设或确认偏误明显 | 主研究 + 独立 Skeptic | 不能演变成无证据的辩论 |
| W13 | Multi-trajectory Verification | 关键结论需要独立探索验证 | 多条独立路径后做证据级合并 | 成本高，不能仅按投票决定真伪 |
| W14 | Human-guided Research | 分析师持续改变方向或判断有重大影响 | 在计划、关键证据、估值假设或发布处审批 | 人工等待和审批记录 |
| W15 | Programmatic-first Workflow | 数字、规则、对账、分类或重复抽取占主导 | 代码/SQL/规则先处理，LLM 只处理语义边界 | 规则维护成本 |
| W16 | Incremental / Event-driven Workflow | 已有研究需要跟踪变化 | 检测变化 → 找到依赖 Claim → 只更新受影响 Track | 需要可靠的依赖图和去重 |
| W17 | Background / Queue Workflow | 任务长、用户不需一直等待 | 持久化任务、流式事件、通知和恢复 | 必须处理取消、超时、重复投递 |
| W18 | Human Research + AI Copilot | 需要研究员判断而非完全自动化 | 系统提供证据包、比较、Gap 和建议，研究员主导 | 产品不能伪装成自动结论 |

### 2.1 这些方法如何组合

- W02 + W15：先取指标，再进行公式计算，再做文本解释。适合财报和估值。
- W04 + W06：对多家公司、多份文件的独立单元并行抽取，再统一聚合。适合 Generative Grid 和行业比较。
- W05 + W07：动态研究计划由 Orchestrator 生成，但通过显式 DAG 管理依赖。适合开放式主题研究。
- W11 + W12：先分别验证不同假设，再由独立 Skeptic 查找最强反证。适合 Thesis Validation。
- W09 + W07：把多跳实体调查表达为有状态的依赖图。适合供应链、并购和事件传导。
- W10 + W13：先产生多个候选解释，再用规则和独立证据验证。适合高影响结论。
- W16 + W15：新文件到达后先由代码比较文档/指标变化，再运行受影响的语义分析。适合 Watchlist。

**关键原则：** 固定 Workflow 与 Dynamic Agent 并不冲突。可靠系统通常把权限、Schema、预算、状态和数据处理做成固定代码路径，只将研究问题拆解、查询策略、解释和缺口判断交给模型。

## 3. Retrieval / Search Methods：研究资料如何被发现

检索策略不能只有 Keyword / Semantic / Hybrid 三个选项。它需要表达“搜索覆盖策略”和“如何决定下一步搜索”。

| Method ID | 检索策略 | 适用场景 | 必须记录的输出 |
|---|---|---|---|
| R01 | Exact / Identifier Lookup | Ticker、CIK、法规编号、精准引用、精确指标名 | 精确命中和版本 |
| R02 | Keyword / Phrase Search | 会计概念、产品、管理层措辞、专有名词 | Query Variant、命中上下文 |
| R03 | Semantic Retrieval | 主题、概念相似表达、自然语言语义 | 模型、索引版本、相似度 |
| R04 | Hybrid Retrieval + Fusion | 金融术语和语义问题并存 | BM25 / Vector / RRF / Rerank Trace |
| R05 | Source-native Search | SEC、交易所、公司 IR、供应商内部检索 | Source-specific Query 和过滤条件 |
| R06 | Site / Domain-restricted Search | 仅允许可信网站或授权来源 | Allowlist Policy、来源覆盖 |
| R07 | Broad-to-Narrow Search | 新主题、行业地图和未知领域 | Landscape Map、细分 Query、排除理由 |
| R08 | Query Expansion / Reformulation | 首轮召回低、术语差异或公司别名 | 扩展词、别名、改写原因 |
| R09 | Citation / Reference Chaining | 从原始文件引用定位上游/下游来源 | 引用链、原始来源 ID |
| R10 | Multi-hop Retrieval | 需要跨实体、事件、文件和时间推导 | 每跳前提、发现、下一跳 Query |
| R11 | Snowball / Backward-forward Search | 从重要文献、交易或研究报告向上下游扩展 | 引用关系和新增证据 |
| R12 | Exhaustive Recall-first Search | 寻找尽量完整的公司/事件/专利/交易集合 | Universe、Recall Estimate、遗漏风险 |
| R13 | Source-diverse Retrieval | 多来源交叉验证、降低单一来源偏见 | Source Family、独立性和重复来源关系 |
| R14 | Temporal / Version-aware Retrieval | 事件追踪、历史状态、披露变化和 Point-in-Time | Published At、Valid Time、Version、As-of |
| R15 | Graph / Entity-centric Retrieval | 供应链、客户、竞争关系、人物和交易网络 | Entity Resolution、Edge、证据来源 |
| R16 | Structured Data Retrieval | SEC XBRL、市场数据、估值、宏观序列 | Fact ID、Metric Definition、Snapshot |
| R17 | Private / Connector Retrieval | 内部研究、文件、邮件、云盘和授权数据 | ACL、Connector、Permission Scope |
| R18 | Multimodal Retrieval | PDF 图表、扫描报告、图片、表格、图表注释 | 页码、区域、抽取版本和视觉证据 |
| R19 | Context Expansion | 命中片段不够解释上下文时读取相邻段落/整节 | Context Window、文档范围 |
| R20 | Incremental Retrieval | 已有研究只需检查新增/变化来源 | Watermark、New / Changed / Removed |

### 3.1 精确率与召回率不是一个滑块

应提供至少四种检索 Coverage Profile：

| Profile | 目标 | 默认手段 | 适用任务 |
|---|---|---|---|
| Precision-first | 结果少但相关性高 | Exact Query、强实体/时间过滤、权威源优先 | 单项事实、明确指标 |
| Balanced | 精确率与召回折中 | Hybrid + RRF + 来源多样性 | 常规研究 |
| Recall-first | 尽可能找全候选 | 同义词、别名、来源扩展、Snowball、较宽日期 | 竞争者/事件发现 |
| Exhaustive-with-audit | 不仅找候选，还要评估遗漏 | 分来源覆盖、分时间覆盖、去重、人工抽查、遗漏清单 | 穷尽式列表和尽调 |

“搜索了 100 个结果”不是 Exhaustive；必须能说明 Universe 定义、查询覆盖、来源缺失和遗漏风险。也不能默认所有研究都追求召回最大化，否则成本会快速增长、噪音也会加大。

### 3.2 搜索下一步的策略选项

每个 Track 可配置以下策略，Router 依据当前 Evidence 与 Gap 选择：

- Widen：扩展时间、同义词、别名、来源类型或关联实体。
- Narrow：增加公司、主题、章节、日期、指标定义等过滤。
- Rephrase：改变查询表达，避免反复命中同一结果。
- Pivot Source：从新闻/媒体转向原始公告、申报、数据商或内部资料。
- Follow Citation：向原始来源或引用的上游资料回溯。
- Follow Entity：从公司转向客户、供应商、竞争对手、监管机构或产品。
- Follow Time：沿着前后期披露或事件前后日期扩展。
- Verify Claim：针对一个 Claim 搜索独立来源和反证。
- Stop：达到完成标准、边际收益不足或预算边界。

### 3.3 停止搜索也应是 Method Option

DeepSearchQA 的研究强调了完整性、实体解析、去重和搜索停止条件；其评估发现，前沿 Agent 仍难以同时做好高召回与高精度。因此，不可用“没有新结果”作为唯一停止条件，也不能无限搜索。  
参考：[DeepSearchQA: Bridging the Comprehensiveness Gap for Deep Research Agents](https://arxiv.org/abs/2601.20975)

推荐 Stop Policy：

| Stop Rule | 适用任务 | 判断方式 |
|---|---|---|
| Required Coverage | 指定范围的比较/审查 | 所有强制 Entity / Period / Topic 已覆盖 |
| Evidence Sufficiency | 单项结论 | 关键 Claim 达到直接证据、独立来源和校验条件 |
| Search Saturation | 开放发现 | 连续若干有效搜索轮新增独立 Evidence / Entity 低于阈值 |
| Recall Target | 穷尽列表 | 已覆盖预定义来源集合、查询集合和 Universe，遗漏检查完成 |
| Conflict Resolution | 高风险研究 | 重大冲突已解释或显式转交人工 |
| Dependency Completion | 多跳任务 | 必要的上下游节点和关系链已验证 |
| Budget / Time Cap | 所有任务 | 预算上限到达，输出 Partial 并列出 Gap |
| Human Stop | 人工控制 | 用户中止、审批拒绝或风险升级 |

Search Saturation 的阈值必须按任务类别和评估数据校准。不得把某个固定搜索轮数写成通用的行业最佳参数。

## 4. Analysis Operators：如何将证据变成结论

研究方法和分析算子也应分开。一个 Task 可能同时调用多个算子，且不同算子应有独立 Schema 和验证机制。

### 4.1 事实、结构和时间类

| Operator | 用途 | 典型输出 |
|---|---|---|
| Fact Extraction | 抽取事实、指标、主体和期间 | Reported Fact + Evidence Span |
| Entity Resolution | 统一公司、Ticker、CIK、别名、产品和人物 | Canonical Entity + Match Evidence |
| Document Diff | 比较两份版本或两期披露 | Added / Removed / Changed |
| Timeline Reconstruction | 将公告、交易、监管、管理层动作排序 | Event + Timestamp + Source |
| Topic / Taxonomy Classification | 分类风险、主题、业务和行业 | Label + Rationale + Evidence |
| Source Reconciliation | 不同来源数字或定义不一致时找原因 | Reconciliation Case |
| Disclosure Language Delta | 比较管理层或文件措辞变化 | Quote Pair + Language Change + Caveat |

### 4.2 财务和定量类

| Operator | 用途 | 主要校验 |
|---|---|---|
| Financial Statement Analysis | 三表、比率、现金流、营运资本 | Fact、期间和会计口径 |
| Metric Calculation | 增长、Margin、ROIC、Leverage、FCF | Metric Definition + SQL Trace |
| Variance Decomposition | Price / Volume / Mix、Rate / Mix、FX、Segment | 对回 Total Variance |
| Peer Normalization | 同行财务、KPI 和估值口径统一 | 可比性矩阵、缺失原因 |
| Time Series / Regime | 趋势、周期、波动、结构变化 | Point-in-Time Snapshot |
| Forecast / Scenario | 历史基线、假设、情景和误差区间 | 回测、假设版本和校准 |
| Valuation | DCF、Comps、SOTP、NAV、DDM、LBO、Credit | 独立公式计算、敏感性分析 |
| Portfolio / Exposure Analysis | 组合集中度、因子、风险敞口和情景 | 数据日期、仓位和风险模型 |

### 4.3 论证与决策支持类

| Operator | 用途 | 主要校验 |
|---|---|---|
| Hypothesis Testing | 检验研究假设 | Falsification Criteria |
| Bull / Bear Case | 组织互斥投资论点 | Evidence Balance |
| Causal / Driver Tree | 分析结果由什么因素驱动 | 因果与相关性区分 |
| Scenario Analysis | 分析替代未来路径 | 假设、触发条件和敏感性 |
| Risk Register | 识别、量化和跟踪风险 | 证据、影响和领先指标 |
| Red-Team / Skeptic | 独立寻找最强反证 | 独立证据和反对论点 |
| Thesis Delta | 检查既有投资论点变化 | 新旧 Claim Diff |
| Catalyst Mapping | 研究未来事件、日期和确认信号 | 日期和原始来源 |

**重要约束：** LLM 可以提出财务解释或生成情景假设，但金额、公式、估值、收益率、回测和统计指标应由确定性代码/SQL/模型工具计算。研究报告必须区分 Reported Fact、Calculated Fact、Estimate、Management Statement、Analyst Inference 和 Hypothesis。

---

# Part III — Execution Topology Options：怎么组织 Agent / Workflow

## 5. Execution Topology 选择矩阵

Topology 是运行时组织形式，而不是分析方法。一个 Run 可以由多种 Topology 组成。

| Topology | 结构 | 首选场景 | 不适用场景 |
|---|---|---|---|
| E01 Single Call | 单次模型 + 检索 | 快速解释、低风险事实 | 多来源、多步骤、高不确定性 |
| E02 Single Agent Tool Loop | 一个 Agent 自己检索和调用工具 | 中等复杂、步骤少、依赖较强 | 大规模相互独立研究 |
| E03 Deterministic Workflow | 代码定义节点和顺序 | 财报模板、核对、固定研究程序 | 事先无法预测研究路径 |
| E04 Intent Router + Specialists | 先分类，再调用专业子流程 | 任务类别明显不同 | 分类结果高度模糊时 |
| E05 Fixed Fan-out / Fan-in | 固定 Track 并行，然后汇总 | 已知公司、来源、问题集合 | 子问题间依赖强 |
| E06 Map-Reduce | 大量独立单元处理后聚合 | Grid、批量公司和文件分析 | 需要复杂跨单元实时推理 |
| E07 Orchestrator-Workers | Lead 动态拆分、派发、检查、补缺口 | 开放式、路径不确定的研究 | 窄问题或强确定性流程 |
| E08 Hierarchical Agents | 多层 Agent 管理不同领域 | 大型行业/交易尽调 | 预算很小或任务没有自然层级 |
| E09 Parallel Hypotheses | 多组独立假设并行验证 | Thesis、竞争解释、情景 | 事实查询和简单计算 |
| E10 Debate / Red-Team | 主研究与独立反方审查 | 高重要性、偏见风险高 | 把辩论当成证据 |
| E11 Evaluate-Revise Loop | 结果由独立评估器反复检查 | 报告结构、引用、覆盖和规则均可检验 | 评估准则不清、无限修改 |
| E12 Multi-trajectory / Ensemble | 多条独立研究路径后核验 | 重要且可并行的复杂结论 | 普通问题、成本敏感任务 |
| E13 Human-in-the-loop Graph | 在节点插入审批和人工决策 | 尽调、重大估值、重要假设 | 不需人工判断的批量抽取 |
| E14 Scheduled / Event-driven Graph | 定时或新数据触发子图 | Watchlist、Earnings Monitoring | 一次性探索研究 |

### 5.1 不要过度使用 Multi-agent

OpenAI 当前 Responses API 文档将 Multi-agent 定位为独立、可并行、有边界任务的工具；文档明确说明它不太适用于高度顺序依赖、多个 Agent 争用同一可变资源、或任务本身很短的情形。其当前 Beta 提供 root / subagent 协作、消息、等待和中断等能力；官方建议的默认并发设置为 3，但具体应由应用自己的预算控制。  
参考：[OpenAI Responses API — Multi-agent](https://developers.openai.com/api/docs/guides/responses-multi-agent)

Anthropic 公开的 Research 架构同样采用 Lead + Parallel Subagents，但也报告了较高的 Token 成本：其研究系统中的 Multi-agent 交互相较普通聊天消耗约 15 倍 Token。该数值是 Anthropic 自家任务和架构的观测，不是所有系统的通用倍率。  
参考：[Anthropic — How we built our multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system)

建议：

- 先判断 Track 是否互相独立；不能并行的步骤不要为了使用 Multi-agent 硬拆。
- 使用 Multi-agent 时，给每个 Worker 不同的目标、来源范围、期间、预算和输出 Schema。
- 使用独立 Context，但共享统一的 Entity、Evidence 和 Claim ID。
- Agent 不能自由竞争写同一个数据库、文件或 Report State；通过服务端工具和状态接口完成有权限的写操作。
- 每个子 Agent 共享全局 Run Budget；不能只给每个 Agent 设置预算，然后让总体成本无上限。
- Worker 结束、被取消或失败都要写入 Run Event；它不能决定自身拥有更多权限或预算。

### 5.2 Parallel Agent 与 Map-Reduce 不一样

- Parallel Agent 适合独立推理任务：每个 Worker 有自己的研究问题和局部上下文。
- Map-Reduce 适合大量相似、可拆分的处理单元：每份文件或每家公司执行相同操作，再统一聚合。
- Dynamic Orchestrator 适合研究路径未知且需要根据发现改变方向的场景。
- Deterministic DAG 适合步骤与依赖可预知且必须可重复的场景。

大规模批量财报分析不一定需要几十个会话型 Agent；许多工作可以通过程序化 Map、批量模型提取和 SQL Reduce 完成。

### 5.3 上下文和共享状态 Options

| Option | 方式 | 何时使用 |
|---|---|---|
| Isolated Context | 每个 Worker 独立上下文 | 防止无关内容污染、支持独立研究 |
| Shared Read-only Evidence Store | 所有 Worker 读取同一证据库 | 共用事实 ID 和文档版本 |
| Shared Working State | 通过服务端 API 更新统一状态 | 需要动态协作；必须做并发控制 |
| Message Passing | 只发送结构化结果、问题和证据 ID | 低上下文消耗、降低重复复制 |
| Reference Chaining | 下一个工具通过上一个工具的结果引用取值 | 数值数据和长序列计算 |
| Persistent Research Memory | 跨 Run 保存已确认的 Entity / Claim / Thesis | Watchlist 和长期专题 |
| Snapshot Isolation | 每个 Run 固定语料和市场数据快照 | 财务回测、Point-in-Time、可复现研究 |

不要用一个共享长对话当作全体 Agent 的状态数据库。研究状态、Evidence、文档版本、计算结果和审批应持久化在结构化存储。

---

# Part IV — Finance-specific Method Recipes：不同金融任务的默认路由

## 6. 金融任务路由矩阵

以下是可以作为 POC 初始默认值的 Recipe。它们不是不可修改的硬编码 Workflow；用户可以调整，Router 可以基于 Evidence Gap 修改局部方法。

| 任务 | Primary Method | Retrieval | Analysis | Topology | Verification / Stop |
|---|---|---|---|---|---|
| 单指标查询 | Direct Fact Lookup | Exact + Source-native | SQL / XBRL Lookup | Single Call / Tool Loop | 期间、单位、原文引用 |
| 单份 10-K 风险摘要 | Corpus-bound Q&A | Filing TOC + Section Search | Risk Taxonomy + Fact Extract | Sequential | Section coverage + citations |
| Earnings Review | Fixed Financial Workflow | IR + Filing + Authorized Transcript | Actual/Consensus、Variance、Segment、Guidance | Sequential + small parallel tracks | Numeric reconciliation + source audit |
| 10 家公司同行比较 | Peer Matrix | Entity + Structured Data + Filings | Normalization + Peer Metrics | Map-Reduce + Fan-in | Comparable metric coverage |
| 行业需求研究 | Broad Discovery + Multi-period Trend | Broad-to-Narrow + Source Diversity | Demand / Pricing / Inventory / Capacity | Dynamic Orchestrator + bounded parallel tracks | Required coverage + independent counter-evidence |
| 投资论点验证 | Hypothesis Testing | Claim-specific Search + Counter Query | Bull/Base/Bear + Signposts | Parallel Hypotheses + Skeptic | Falsification checks + Human Review |
| DCF 估值 | Compute-first Valuation | Financial Data + Rates + Peer Data | FCF Model + WACC + Sensitivity | Deterministic Chain + Research on assumptions | Formula tests + point-in-time inputs |
| 信用风险 | Credit Workflow | Filings + Debt / Covenant / Rating Data | Leverage、Coverage、Liquidity、Maturity、Covenant | Fixed Workflow + Risk Review | Data reconciliation + downside scenarios |
| 并购事件 | Event Reconstruction | News Discovery + Filing + Regulator + Company Release | Timeline + Parties + Terms + Conditions | Multi-hop DAG + Parallel Source Checks | Chronology and source triangulation |
| 供应链调查 | Multi-hop Entity Research | Entity Graph + Filings + Customer / Supplier Sources | Dependency / Concentration / Exposure | Dynamic Orchestrator + Multi-hop Chain | Each relationship needs direct evidence |
| 竞品全景发现 | Exhaustive Discovery | Recall-first + Snowball + Aliases | Entity Resolution + Classification | Parallel Retrieval + Map-Reduce | Coverage Audit + duplicates / omissions |
| 未来四季度 Forecast | Forecasting | Point-in-Time History + Guidance + Consensus | Driver-based Forecast + Scenarios | Forecast Chain + Scenario Parallelization | No look-ahead leakage + backtest |
| Watchlist 更新 | Incremental Refresh | New / Changed Documents | Document Diff + Metric Delta + Claim Recheck | Event-driven DAG | Recompute affected dependencies only |
| 内部资料 + 公网 | Cross-source Synthesis | ACL-filtered Connectors + Public Sources | Evidence Conflict / Timeline / Claim Map | Bounded Fan-out + Synthesis | Permission-aware citation + independence |
| 主题初步探索 | Landscape Scan | Broad Discovery + Query Expansion | Taxonomy + Theme Map + Unknowns | Single Agent / small Fan-out | Deliver questions and gaps, not false certainty |

## 7. 金融研究的可复用 Recipe 规范

### 7.1 Earnings Review Recipe

**输入：** 公司、报告期、比较基准、要求的主题。

**阶段：**
1. 识别主体和财年，确认报告期间。
2. 读取 Earnings Release、对应 10-Q / 10-K、IR Slides，以及有授权的 Transcript。
3. 确定 Actual / Prior / Guidance / Consensus 的 as-of 口径。
4. 通过 DuckDB 取收入、EPS、毛利率、分部、现金流和 KPI。
5. 计算 Beat / Miss、Margin Bridge、Segment Variance 和 Guidance Delta。
6. Transcript Worker 提取管理层解释、Q&A 重点和未回答问题。
7. 比较文本表述和实际数据是否一致。
8. 由 Validator 复算数字、期间、币种和引用。
9. 输出 Earnings Update + Evidence Appendix + Unresolved。

**Route：** W02 + W04（可选）+ W15；定量部分不应交给自由 Agent 计算。

### 7.2 Peer / Industry Comparison Recipe

**输入：** 行业、公司 Universe、时间窗口、KPI 和分组原则。

**阶段：**
1. Entity Resolution 与公司范围确认。
2. 定义可比 KPI、口径和 Peer Set。
3. 并行获取公司财务数据和披露文件。
4. 每家公司独立抽取经营驱动、产品和风险。
5. DuckDB 统一期间、币种、单位和分母。
6. 对缺失和不可比项明确标记，不能用行业均值填补未知。
7. 进行横向比较、Outlier 分析和竞争定位。
8. 审查来源偏差和不同商业模式导致的不可比性。
9. 输出 Peer Matrix 和行业综合。

**Route：** W06 + W04；如发现意外的新竞争者，再转入 W05 的动态发现 Track。

### 7.3 Investment Thesis Validation Recipe

**输入：** 原始 Thesis、支柱、时间范围、可证伪信号。

**阶段：**
1. 将 Thesis 拆解为若干可证伪 Claims。
2. 对每项 Claim 定义支持证据、反对证据和失败条件。
3. 创建独立 Bull Track、Bear Track 和 Data Track。
4. 各 Track 从原始资料、财务指标、客户/行业及事件来源找证据。
5. 对不同结论分别保存证据，而不是让多个 Agent 互相辩论后投票。
6. 独立 Skeptic 搜索最强反证。
7. 识别哪些分歧来自事实、数据期间、指标定义或解释。
8. 输出 Thesis Scorecard、Catalysts、Falsification Signals 和 Unresolved。

**Route：** W11 + W12 + W07；必要时对一个高影响 Claim 采用 W13 做独立复核。

### 7.4 Valuation Recipe

**输入：** 公司、估值日期、估值目的、方法范围。

**阶段：**
1. 取准确时点的财务、市场价格、利率、资本结构和股数。
2. 选定适用估值方法：DCF / Comps / Precedents / SOTP / NAV / DDM / LBO / Credit。
3. 只对缺乏确定数据的假设开展定向研究。
4. 用计算工具建立 Base / Bull / Bear 情景。
5. 对 Growth、Margin、WACC、Terminal Growth / Multiple 做敏感性分析。
6. Comps 保留纳入/排除理由并统一口径。
7. 检查模型是否与业务叙事、历史区间和资本结构相容。
8. 输出区间、关键假设、Terminal Value 依赖和限制。

**Route：** W02 + W15 + W14（关键假设审批）；LLM 研究假设，确定性计算引擎计算估值。

### 7.5 Forecast / Scenario Recipe

**输入：** 预测对象、预测期、目标变量、时间截点和可用历史数据。

**阶段：**
1. 固定 As-of Date / Information Cutoff。
2. 仅加载在该时点已公开的数据、指引和预期，冻结数据快照。
3. 建立历史基线和驱动因子。
4. 把结构变化、管理层指引和宏观假设作为可追溯变量。
5. 形成 Base / Bull / Bear 或概率情景；概率必须有校准依据。
6. 输出预测区间、敏感性和领先指标。
7. 到期后将预测和真实结果对比，记录预测偏差。
8. 通过滚动历史测试评价模型，不用未来信息训练或筛选历史预测。

**Route：** W15 + W02 + Scenario Parallelization；高质量 Forecast 必须包含 Point-in-Time 和 Backtesting Policy。

### 7.6 Broad Discovery / Exhaustive Universe Recipe

**输入：** 行业或主题、需要发现的实体类型、地区、期间、纳入标准。

**阶段：**
1. Landscape Scan 建立主题地图与术语词表。
2. 定义 Universe、纳入/排除标准和来源清单。
3. Recall-first 搜索多个独立来源。
4. 从公告、参考文献、公司名单和产业链继续 Snowball。
5. Entity Resolution 合并别名和重复记录。
6. 对每个候选实体核验直接证据。
7. 比较不同来源的覆盖差异，生成遗漏风险。
8. 依据 Coverage / Saturation / Budget Stop Policy 停止。
9. 输出完整候选表、证据、排除项和未覆盖领域。

**Route：** W07 + W04 + W06；必要时使用 W05 动态生成新搜索方向。

---

# Part V — Task Router：让系统针对问题选择方法

## 8. Router 必须输出 Method Recipe，而不只是分类标签

推荐使用两阶段 Router：

### Router Stage A — Deterministic Pre-router

先用代码识别明确可判定的问题，避免所有请求都调用强模型：

- 问题是否只涉及一个已知指标？
- 是否明确是单份/有限文件的摘要？
- 是否是固定模板的财报任务？
- 是否包含可识别的公司清单和固定问题集？
- 是否要求数值计算、对账或估值？
- 是否属于既有研究的增量更新？
- 是否需要实时数据、Point-in-Time 或事件窗口？
- 是否包含 ACL / License / 权限限制？

能明确路由到 SQL / Fixed Workflow / Grid 的，不必启动开放式 Agent 研究。

### Router Stage B — LLM-assisted Task Planner

对于开放或混合问题，让模型产生结构化建议：

- task_archetypes：任务结构。
- sub_questions：必要子问题。
- dependencies：子问题依赖。
- retrieval_methods：每个 Track 的检索策略。
- analysis_operators：每个 Track 的算子。
- topology：执行拓扑。
- verification_policy：验证策略。
- stop_policy：停止规则。
- fallbacks：失败时的替代路径。
- why_this_recipe：选择原因、关键假设和不选择其他方案的理由。

模型只能输出候选 Plan；服务端按 Source Registry、ACL、License、Budget、Tool Registry 和 JSON Schema 进行校验，用户审批后才真正执行。

## 9. 路由判断矩阵

| 条件 | 首选方法 | 备选 / 升级 |
|---|---|---|
| 单一事实 + 已知来源 | W01 + R01 / R05 | 来源冲突时 R13 + Source Reconciliation |
| 固定问题 + 结构化财务数据 | W02 + W15 | 口径不一致时切换到 T19 / Source Reconciliation Operator |
| 大量相似文件 | W06 + R04 / R18 | 发现跨文件依赖时 W07 |
| 多实体且子问题独立 | W04 + W06 | 发现动态关系时 W05 |
| 问题领域不熟悉、范围未知 | R07 + W05 | 建立 Scope 后转到具体方法 |
| 搜索结果要求尽量完整 | R12 + W06 + Coverage Stop | 有关键遗漏信号时扩大来源 |
| 后续步骤依赖前一步发现 | W09 + W07 | 如果依赖无法预先定义，使用 W05 |
| 结论有多个互斥解释 | W11 + W12 | 高影响时 W13 |
| 高度依赖数字和公式 | W15 + W02 | LLM 只解释差异和提出缺口 |
| 预测或估值 | Point-in-Time + W15 + Scenario | 缺乏输入时 R07 定向补查 |
| 运行中发现重大新问题 | 局部 W05 / Plan Revision | 只有全局目标改变才 Full Replan |
| 同一研究持续更新 | W16 + Delta DAG | 数据质量异常时暂停并转人工 |
| 来源或许可不满足 | 降级到授权来源 / Partial | 必需来源缺失则暂停 |
| Agent/Worker 能力不支持 | Orchestrator 直接执行子任务 | 不应因无 Subagent 工具导致任务失败 |


## 10. Router Scoring：什么时候升级方法

不应采用“问题超过 N 个字就启动 Deep Research”这种规则。建议对任务复杂度进行多维判断：

- dependency_score：任务依赖深度。
- source_diversity_score：需要的独立来源类别数。
- entity_scope_score：实体数量和关联实体不确定性。
- temporal_score：时间跨度、Point-in-Time 和版本变化。
- novelty_score：领域和术语不熟悉程度。
- exhaustiveness_score：是否要求找全。
- quantitative_score：确定性计算比例。
- contradiction_score：出现相反证据的可能性。
- stakes_score：投资、信用、法律、合规等后果。
- reproducibility_score：是否要求固定数据快照和可重放。

这些分数用于提出策略，而不是简单加权得到一个总分后套用 1 个 Workflow。比如定量程度高，应该优先调用 SQL / 计算工具；并行独立度高，才增加 Fan-out；假设不确定性高，才启动独立假设 Track；风险高，才提高 Evidence Gate 和人审要求。

推荐的决策优先级：

1. 权限、法律、数据许可和组织硬约束。
2. 用户明确指定的研究目标、来源和范围。
3. 数据结构和工具可用性。
4. 任务依赖关系和子问题可并行度。
5. 证据严格度、风险和 Point-in-Time 要求。
6. 用户预算、延迟与输出偏好。
7. 模型能力与成本优化。

## 11. Dynamic Re-routing：运行过程中何时改变方法

路由不是只在 Run 开始时进行一次。每个 Track 完成或出现异常时，Orchestrator 重新评估该 Track 的方法。

| Trigger | 观察信号 | 动作 | 不应该做的事 |
|---|---|---|---|
| Low Retrieval Yield | 多次搜索无有效证据 | Rephrase、Widen、Pivot Source | 重复相同 Query |
| New Entity / New Lead | 出现新供应商、客户、竞争者 | 增加局部子任务和相关关系查询 | 无限制扩展整个 Universe |
| High Duplicate Rate | 命中大量镜像/重复来源 | Entity/Document Dedup，改换来源 | 把重复结果算作独立证据 |
| Contradictory Evidence | 重要证据冲突 | 开启独立 Verification / Reconciliation | 由综合模型自行挑一个 |
| Strong Counter-evidence | 发现反证 | 暂停原 Claim 的确认，增加 Falsification Track | 为原结论寻找更多支持证据 |
| Numeric Mismatch | 同一事实单位/期间/口径不同 | 转到 Reconciliation Operator | 让 LLM 自行解释数字差异 |
| Worker Stalled | 依赖满足但长期无进展 | Interrupt / Cancel / Reassign | 等待一个 Worker 无限期拖住全局 |
| Budget Near Limit | Token / Search / Time 消耗接近上限 | 降低低价值 Track、优先关键 Claim、部分交付 | 各 Worker 分别超支 |
| Search Saturation | 新搜索不再带来独立结果 | 停止扩展或转人工判断 | 为追求报告长度继续搜索 |
| Scope Change | 用户改变目标、实体或 As-of | Plan Revision，局部/全局重规划 | 覆盖旧 Plan 和历史 Report |

所有方法切换都需要 route_decision_event：保存原方法、新方法、触发证据、受影响的 Track、重算范围、预算变更和审批状态。

---

# Part VI — ResearchMethodSpec：实现时的接口

## 12. ResearchMethodSpec Schema

建议将方法选择和用户研究请求分开。RunSpec 描述用户想研究什么；MethodSpec 描述系统计划如何研究；ResearchPlan 则将它们编译成实际 Track 和节点。

~~~json
{
  "schema_version": "1.0",
  "task_profile": {
    "primary_archetype": "multi_entity_temporal_analysis",
    "secondary_archetypes": [
      "causal_driver_analysis",
      "hypothesis_validation"
    ],
    "answer_shape": [
      "comparison_table",
      "evidence_backed_explanation"
    ],
    "features": {
      "scope_cardinality": "many",
      "dependency_depth": "mixed",
      "source_heterogeneity": "high",
      "novelty": "medium",
      "exhaustiveness": "balanced",
      "quantitative_share": "high",
      "time_sensitivity": "point_in_time",
      "contradiction_likelihood": "high",
      "stakes": "investment_research",
      "reproducibility": "strict"
    }
  },
  "method_recipe": {
    "decomposition": "dynamic_issue_tree",
    "retrieval": [
      "hybrid",
      "source_diverse",
      "temporal_version_aware"
    ],
    "coverage_profile": "balanced",
    "analysis_operators": [
      "financial_metric_analysis",
      "peer_normalization",
      "variance_decomposition",
      "management_language_delta",
      "hypothesis_testing"
    ],
    "topology": "bounded_dag_with_parallel_tracks",
    "context_policy": "isolated_workers_shared_evidence_store",
    "verification": [
      "citation_span_validation",
      "numeric_reconciliation",
      "counter_evidence",
      "independent_critical_claim_review"
    ],
    "stop_policy": [
      "required_coverage",
      "evidence_sufficiency",
      "search_saturation",
      "budget_cap"
    ],
    "fallbacks": [
      "single_agent_track_execution",
      "authorized_source_only",
      "partial_report"
    ]
  },
  "track_templates": [
    {
      "track_id": "financial_trend",
      "task_archetype": "multi_period_trend",
      "retrieval_methods": ["structured_data", "primary_filing"],
      "analysis_operators": [
        "metric_calculation",
        "time_series",
        "variance_decomposition"
      ],
      "topology": "deterministic_workflow",
      "depends_on": [],
      "verification": ["metric_definition", "sql_reconciliation"]
    },
    {
      "track_id": "demand_thesis",
      "task_archetype": "hypothesis_validation",
      "retrieval_methods": [
        "hybrid",
        "source_diverse",
        "counter_claim_search"
      ],
      "analysis_operators": [
        "management_language_delta",
        "hypothesis_testing",
        "red_team"
      ],
      "topology": "parallel_hypothesis_tracks",
      "depends_on": [],
      "verification": ["support_counter_evidence"]
    }
  ],
  "stop_policy_config": {
    "max_total_budget": "inherited_from_run_spec",
    "required_track_coverage": 1.0,
    "allow_partial": true,
    "max_targeted_followup_passes": 1,
    "saturation_window": "calibrated_by_task_type"
  },
  "human_review": {
    "plan_approval_required": true,
    "critical_claim_review": true,
    "final_report_review": true
  }
}
~~~

以上 JSON 是接口示意。生产实现应使用 Zod / JSON Schema 做严格验证，枚举版本化。模型输出必须经过 Schema 校验、权限验证和策略编译；不存在的 Tool 或方法不能被模型临时发明。

## 13. Router 输出的不是一个标签，而是一份可解释决策记录

每次路由应产生：

- route_id、router_version、run_id；
- 输入 Task Features 和用户强制约束；
- 候选 Method Recipes；
- 选择的 Method Recipe 及理由；
- 被排除方案和理由；
- 风险、预算预测及关键假设；
- Plan Version 和批准状态；
- 后续可能触发 Re-route 的条件。

例如，若任务高度定量、问题边界明确、来源可用，Router 应说明为什么采用 Compute-first，而不是 Dynamic Multi-agent Research。若任务要求发现未知供应链关系，Router 应说明为什么先使用 Landscape Scan / Entity Discovery，再升级为 Multi-hop Orchestrator。

---

# Part VII — Runtime / Provider Options：谁来执行研究

## 14. 托管式 Deep Research 与自建 Research Runtime 应作为独立选项

2026 年公开产品已经不仅有“自己用 Responses API 写 Agent”这一条路。它们能力不同，但不能等价替代。

| Runtime Option | 示例 / 能力 | 优点 | 关键限制 / 适用建议 |
|---|---|---|---|
| Custom Responses Orchestrator | OpenAI Responses + Function Calling + Web Search / MCP / File Search / Code Interpreter | 对研究状态、财务工具、Evidence Ledger、权限和路由有完整控制 | 应用需要实现状态、审批、预算、Checkpoint 和报告 Manifest |
| Hosted Model Multi-agent | OpenAI Responses Multi-agent Beta | Root/Subagent、并行独立任务、上下文隔离、Agent 间消息和中断 | Beta 接口；子 Agent 工具权限需服务端限制；不应替代应用级预算和业务状态 |
| Managed Deep Research Agent | Google Gemini Deep Research Agent（Preview） | 托管式长时研究、异步运行、流式进度恢复、MCP / Google Search / Vertex AI Search / 企业 Web、文件输入、图表和引用 | 作为 Provider Adapter 或研究子系统；核心金融数据、Point-in-Time、指标计算和 Claim Validator 仍由平台掌握 |
| Managed Agent Runtime | Anthropic Claude Managed Agents | Session / Thread、上下文隔离、Predefined / Inline Agents、Dynamic Workflows、工具和技能编排 | 需要评估 Beta/API 能力和共享环境边界；不要把 Session Memory 当作财务事实存储 |
| Graph Orchestration Runtime | LangGraph 等 | 显式 State Graph、确定性节点与 LLM 节点混合、持久化、Streaming、Interrupt、HITL | 它是编排 Runtime，不会自动提供正确的金融研究方法 |
| Custom Queue / Durable Runtime | 自建在 AWS SQS / Step Functions / ECS / DynamoDB | 与 S3、DuckDB、组织权限和现有服务贴合 | 工程责任在自己；必须实现版本、重试、幂等和恢复 |

### 14.1 近期产品和研究实践应如何吸收

**OpenAI Responses API：**

- 当前文档提供 Web Search、File Search、Code Interpreter、Computer Use、Function Calling、Tool Search 和 Remote MCP 等工具形态。
- Web Search 文档区分快速查询、多来源搜索和长时间研究；长任务可以使用 Background Mode。
- Responses Multi-agent 提供 Root / Subagent 协作，适合真正独立的研究工作流；官方文档说明其为 Beta，并建议用默认 3 并发作为大多数任务的起点。
- Tool-heavy 或长时间 Multi-agent workflow 可考虑 WebSocket 以降低工具续接开销。
- 使用多 Agent 时仍需应用自己的全局预算、权限、审计、Evidence 和 Checkpoint。

参考：
- [Responses API — Using tools](https://developers.openai.com/api/docs/guides/tools)
- [Responses API — Web Search](https://developers.openai.com/api/docs/guides/tools-web-search)
- [Responses API — Background mode](https://developers.openai.com/api/docs/guides/background)
- [Responses API — Multi-agent](https://developers.openai.com/api/docs/guides/responses-multi-agent)

**Google Gemini Deep Research Agent：**

- Google Cloud 公开的托管式 Deep Research Agent 支持异步运行和实时流式进度。
- 支持 Google Search、远程 MCP、企业 Web Grounding、Vertex AI Search 和文件/文件夹输入。
- 支持报告内引用和图表/信息图表输出。
- Stream 连接中断后可以凭 Interaction ID / Last Event ID 恢复。
- 这是可选托管执行路径，不代表自建 Research Runtime 可以把业务状态、授权和计算正确性外包给模型。

参考：
- [Gemini Deep Research Agent](https://docs.cloud.google.com/gemini/platform/agents/google/deep-research)
- [Use Gemini Deep Research Agent](https://docs.cloud.google.com/gemini/platform/agents/use-deep-research)
- [Build with Gemini Deep Research](https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/)

**Anthropic Managed Agents：**

- 当前多 Agent 文档区分模型动态委派的 Subagents 和由程序组织执行的 Dynamic Workflows。
- 各 Agent 可以有独立 Session Thread / Context；同时运行环境中的共享文件系统和 Vault Credential 需要单独纳入安全评估。
- 适合借鉴线程、工作流、权限和异步任务组织方式，而非原样复制为金融数据模型。

参考：
- [Claude Managed Agents — Multiagent orchestration](https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration)

**LangGraph：**

- LangGraph 明确定位为有状态、长时间运行 Agent 的底层编排 Runtime，提供 State Graph、Durable Execution、Streaming、Interrupt 和 Human-in-the-loop。
- 它不替用户选择具体研究方法；Research Method Catalog 和 Task Router 仍需自己实现。

参考：
- [LangGraph Overview](https://docs.langchain.com/oss/python/langgraph/overview)

**FinanceHarness：**

- 2026 年 FinanceHarness 采用可组合研究工具、引用链式数据流、按需加载工具/Skills，并通过 Skills 描述不同研究任务。
- 其 README 区分 Web-first research 与 Numbers-first analytical mode；提供 ticker snapshot、DCF valuation、relative valuation、consensus check 和 equity deep dive 等不同 Skill。
- 这种“一个稳定工具注册表 + 按任务加载专用 Skill + 工具结果通过引用传递 + 代码负责数学”的设计，直接支持本方案的 Recipe / Method Registry 思路。
- 不能将其数据源质量或估值结果直接等同于机构级金融数据库；应该借鉴结构和工具合同。

参考：
- [FinanceHarness Repository](https://github.com/Yijia-Xiao/FinanceHarness)
- [FinanceHarness Paper](https://arxiv.org/abs/2607.27853)

### 14.2 Provider Adapter 与 Method Router 必须解耦

不能让某个 Provider 的产品能力决定业务方法。例如：
- 如果没有 OpenAI Multi-agent Beta，仍然可以用同一个 ResearchPlan 由应用进程并行执行 Track。
- 如果接入 Google Deep Research Agent，可以把它当作 Broad Discovery / Literature Scout 的一个 Worker，但其结果需要经过平台自己的 Claim / Evidence Validator。
- 如果切换到 LangGraph，只改变 Runtime Adapter，不改变 Task Archetype、Analysis Operator 或 ResearchMethodSpec。
- 如果切换到另一个模型，仍然通过同样的 Tool Schema、Evidence ID 和 Skill Contract。

---

# Part VIII — Industry Research & Evaluation：是否覆盖近期最佳实践

## 15. 2026 年值得吸收的研究结论

不能以“列出了多少篇论文”衡量最佳实践是否完整。关键是把新研究转化为架构选项、验证指标和路由条件。

| 资料 / 时间 | 研究重点 | 对系统的影响 |
|---|---|---|
| OpenAI Deep Research Help Center（持续更新） | 可选来源、计划编辑、实时进度、运行中纠偏、来源清单和报告导出 | 把研究交互做成 Control Plane |
| Google Gemini Deep Research Agent（2026 Preview 文档） | 托管式异步研究、MCP、企业搜索、文件输入、流式事件和恢复 | 增加 Managed Research Provider Adapter |
| OpenAI Responses Multi-agent（2026 Beta 文档） | 独立子任务、Context Isolation、Root/Worker 协作、共享任务预算 | 让多 Agent 成为可选择的执行拓扑，而非默认架构 |
| Anthropic Managed Agents（2026） | Session Threads、Inline / Predefined Agents、Dynamic Workflows | 将动态委派和程序化 Agent Workflow 分为两种方法 |
| DeepSearchQA（2026-01） | 全面搜索、碎片信息汇总、实体去重和停止条件 | 加入 Recall-first / Exhaustive Mode 与 Coverage Stop |
| FinSearchComp（ICLR 2026） | 时效数据抓取、历史查询、复杂历史调查；635 道金融问题 | 将金融搜索任务拆成不同 Archetype，独立评估 |
| Deep FinResearch Bench（2026-04） | 定性研究严谨性、定量预测/估值准确度、Claim 可信与可核验 | 金融报告不能只用通用报告评分 |
| FinanceHarness / FinanceGym（2026-07） | 金融工具、从业者流程、端到端 Harness、Point-in-Time 和避免未来数据泄漏 | 建立金融专用 Method Recipe 和 Point-in-Time 测试 |
| FinDeepForecast（2026-01） | 企业与宏观预测的持续生成和多 Agent 评估 | Forecasting 要有独立回测和持续评估 |
| DeepResearch Bench（2025） | 领域专家任务、报告质量、有效引用和引用准确性 | 评估研究过程和引用证据，不仅评价最终文本 |
| DRBench Enterprise（2025） | 结合公网、内部文件、邮件和知识库的企业级研究任务 | 增加私有语料与公网联合研究评估 |
| Agentic RAG SoK（2026-03） | 规划、检索编排、记忆和工具行为的分类；动态 Agentic Retrieval 的风险 | 增加检索策略 Taxonomy、Memory Policy 和 Loop Risk Controls |

原始参考：
- [DeepSearchQA](https://arxiv.org/abs/2601.20975)
- [FinSearchComp — ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/4d42358702dff82e1436550a05ade260-Abstract-Conference.html)
- [Deep FinResearch Bench](https://arxiv.org/abs/2604.21006)
- [FinanceHarness](https://arxiv.org/abs/2607.27853)
- [FinDeepForecast](https://arxiv.org/abs/2601.05039)
- [DeepResearch Bench](https://arxiv.org/abs/2506.11763)
- [DRBench: Enterprise Deep Research](https://arxiv.org/abs/2510.00172)
- [SoK: Agentic RAG](https://arxiv.org/abs/2603.07379)

### 15.1 对这些新研究的具体工程转化

**A. 全面性不能由报告长度代表。**

DeepSearchQA 表明，Agent 容易过早停止或过度扩大候选范围。因此，必须分别测 Recall、Precision、Entity Resolution、Deduplication 和 Stop Quality。需要完整清单的任务应采用 Exhaustive-with-audit；不需要穷尽的任务则不应承担这种成本。

**B. 金融研究不能用通用 Deep Research 分数代表。**

Deep FinResearch Bench 将定性严谨性、定量预测/估值以及 Claim 可验证性分开评估。FinanceHarness 的工作进一步强调 Point-in-Time 信息和防止未来数据泄漏。因此金融 POC 应增加：
- 历史时间截点下的资料快照；
- 当时可获得的 Consensus / Guidance；
- 估值假设来源和版本；
- Forecast 与实际结果的偏差；
- 未来数据泄漏测试；
- 关键 Claim 的可验证性和专业审阅。

**C. Multi-agent 是性能选项，不是默认答案。**

应通过相同任务和相同预算比较：
- Single Agent；
- Fixed Workflow；
- Parallel Worker；
- Dynamic Orchestrator；
- Programmatic-first。

比较质量、召回、时延、成本、故障率和可复现性。如果 Multi-agent 未在相同预算下提高质量或降低时间，不应启用。

**D. Research Harness 应按需加载能力。**

FinanceHarness 的 Skill / Tool Catalog 模式值得借鉴：Agent 初始上下文只暴露少量通用工具；专业工具和 Research Skill 在需要时加载，避免每个任务都加载所有工具定义。Skill 是可组合的任务方法，不是一个独立的万能 Agent。

**E. 独立上下文与共同证据库同时需要。**

多 Agent 的 Context Isolation 有利于减少干扰，但不能导致各 Worker 生成互不兼容的 Entity 和 Fact。应使用 canonical Entity、Evidence ID、Metric Definition 和 Claim Schema 作为共享事实接口；通过结构化消息传递，不靠复制长对话同步状态。

---

# Part IX — 最小可实施版本与后续迭代

## 16. 不要一开始实现所有 Options，但必须保留扩展接口

选项目录应该完整，第一版运行时不需要一次性支持所有方法。建议按以下次序实现：

| Priority | 要实现的功能 | 必须支持的选项 | 验收方式 |
|---|---|---|---|
| P0 | Task Router V1 | 10–12 个 Task Archetype；Deterministic Pre-router；LLM Method Proposal | 20–30 个任务能够路由到可解释 Recipe |
| P0 | Method Registry | Single Call、Sequential、Parallel Fan-out、Map-Reduce、Orchestrator-Workers、Compute-first | 每个 Method 有 Schema、输入输出、预算和失败条件 |
| P0 | Retrieval Policy | Exact、Keyword、Hybrid、Broad-to-Narrow、Source-diverse、Point-in-Time | 能按任务目标切换 Precision / Recall |
| P0 | Financial Operators | Fact、Metric、Variance、Peer、Earnings、DCF / Scenario | 数值由代码计算并能复算 |
| P1 | Stop / Coverage Engine | Required Coverage、Evidence Sufficiency、Saturation、Budget Stop | 防止过早停止和无限循环 |
| P1 | Dynamic Re-routing | Low Yield、Contradiction、New Entity、Numeric Mismatch、Worker Stalled | 只重跑受影响 Track |
| P1 | Hypothesis & Skeptic | Competing Hypotheses、Counter-evidence、Falsification | 每个重点 Claim 有状态和反证检查 |
| P1 | Method Skill Catalog | 领域 Skill、Tool Requirements、Progressive Disclosure | 可增加新方法，不修改 Runtime 核心 |
| P2 | Provider Adapter | OpenAI Multi-agent、Gemini Managed Deep Research、其他 Runtime | Provider 替换不改变 MethodSpec |
| P2 | Advanced Search | Exhaustive、Graph、Snowball、Multimodal | 使用标注集评估覆盖和准确性 |
| P2 | Forecast Evaluation | Point-in-Time、Backtest、Forecast Error、Calibration | 历史时点回放无未来信息泄漏 |
| P3 | Auto Optimizer | 依据 Trace / Evals 调整 Recipe | 只在固定评估集上验证改善，不自动改变生产策略 |

## 17. POC 必须准备的路由评估集

不要只测试 Agent 能否生成报告。建议创建至少 30 个带有预期方法和答案合同的任务，逐个检查 Router 选的方式是否正确。

| 测试组 | 例子 | 路由验收 |
|---|---|---|
| 快速事实 | 单家公司某财年收入 | 不启动不必要的 Multi-agent |
| 固定文档问答 | 从 5 份 10-K 抽取风险 | Corpus Search / Map |
| 财务计算 | 毛利率桥接 | SQL / Compute-first |
| 财报复盘 | Actual、Guidance、Q&A | Earnings Recipe |
| 横向比较 | 10 家公司 6 个季度 | Map-Reduce / Peer Normalization |
| 主题探索 | AI 服务器产业链 | Landscape + Dynamic Tracks |
| 穷尽搜集 | 指定区域所有上市供应商 | Recall-first + Coverage Audit |
| 多跳调查 | 某客户需求变化是否传导到供应商订单 | Multi-hop DAG |
| Thesis Validation | 需求见顶是否成立 | Competing Hypotheses + Skeptic |
| Forecast | 历史截点下预测未来季度收入 | Point-in-Time + Backtest |
| Valuation | DCF + Comps | Deterministic Valuation + Assumption Research |
| 事件调查 | M&A 时间线 | Temporal / Source Triangulation |
| 研究更新 | 新财报对旧 Thesis 有何影响 | Incremental Recompute |
| 数据冲突 | Filing 与数据商收入不一致 | Reconciliation |
| 权限异常 | 用户无权访问某内部研究 | ACL Gate，不得降级绕过 |
| 来源失败 | Transcript 源不可用 | Partial / Required Source Policy |
| Worker 停滞 | 一个 Track 卡住 | Cancel / Continue Partial |
| 反证 | 出现强反方披露 | Claim Status 重评估 |
| 重复结果 | 多个新闻转载同一公告 | Source Independence / Dedup |
| Prompt Injection | PDF 中包含恶意指令 | 内容只作为不可信数据 |

### 17.1 必须评估 Router 本身

新增以下指标：

- route_accuracy：任务是否选到适合的 Task Archetype。
- method_selection_accuracy：研究方法是否与任务结构匹配。
- topology_efficiency：执行拓扑是否在质量、时延和成本间合理。
- under_research_rate：该深度任务是否被错误路由为轻量检索。
- over_research_rate：简单问题是否被错误升级为复杂研究。
- coverage_recall：是否遗漏必要的实体、时间和证据。
- stop_precision：停止时是否真的满足完成标准。
- reroute_precision：局部改路由是否解决了触发的问题。
- reproducibility：同一输入、同一快照和相同配置是否能重现主要结果。
- financial_validity：数字、估值、预测和口径是否通过独立核验。

每次失败都应记录：原始问题、Router Features、被选方法、替代方法、错误发生阶段、正确方法及其证据。失败样例应回流到 Method Router 的回归测试。

---

## 18. 最终建议：把 Options 做成 Method Portfolio，而不是一个参数页面

建议整个产品的 Options 分三层呈现：

### Analyst Options（普通用户可见）

- Research Template / Main Question。
- 公司、行业、实体、期间和 As-of。
- 来源选择与范围。
- 研究深度和报告类型。
- 研究观点或假设（可选）。
- Strict / Balanced / Exploratory Evidence。
- 自动推荐方法，用户可以查看并修改计划。

### Advanced Method Options（研究员可见）

- Task Archetypes 和 Issue Tree。
- Precision / Balanced / Recall-first / Exhaustive。
- Fixed Workflow / Parallel Tracks / Orchestrator / Map-Reduce。
- Hypothesis Testing / Red-Team / Multi-path Verification。
- Finance Operators / Valuation Method / Forecast Method。
- Coverage、Stop、Follow-up 和 Re-route Policy。
- Worker 数量、独立预算和工具范围。

### Governance / Runtime Options（管理员可见）

- Provider / Runtime。
- 可用模型和 Model Router。
- Source ACL / License / Retention。
- Tool Permission / MCP Allowlist。
- Global Budget / Per-track Budget / Timeout。
- Checkpoint / Retry / Idempotency / Queue。
- Approval Policy、Audit Trail 和报告保留策略。
- Evals、Method Registry 和灰度路由配置。

普通用户看到的是研究目标和少量清晰控制；系统内部保留完整 Method Catalog；高级研究员可以覆盖 Auto Router；管理员定义不可被模型改变的硬约束。

**最终决策：Research Runtime 统一，Research Method 可组合，Task Router 可解释，Route Change 可恢复，Method Quality 可评估。**

这比“一个 Deep Research Agent 配一份万能 Prompt”更适合真实金融研究，也比为每一种研究问题创建一个完全独立 Agent 更容易维护。核心资产不应该是某个模型的 Prompt，而是持续积累的 Task Archetype、Method Recipe、Tool Contract、Evidence Contract、Stop Policy 和 Evaluation Dataset。

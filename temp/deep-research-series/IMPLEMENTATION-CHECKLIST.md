---
title: "Deep Research 实施总 Checklist"
date: 2026-12-26
description: "将 Deep Research 系列设计转为可执行工程计划，逐项跟踪实现、测试、验证和交付。"
tags: [Deep Research, Checklist, Implementation, POC]
---

# Deep Research 实施总 Checklist

> 本清单是本系列的唯一实施进度入口。任务只有在代码已提交、自动化测试通过、验收条件满足并回写证据后，才能标记为完成。

## 状态定义

- [ ] **待办**：尚未开始。
- [~] **进行中**：已开始，但未满足全部验收条件。
- [x] **已完成**：代码 / 文档交付、测试和验收均已完成。
- [!] **阻塞**：存在明确外部依赖或需要用户决策，并写明原因。

**重要区分：** 已有设计文档、接口示例或伪代码，不等于代码已实现。凡是仅有设计的项目，工程状态仍保持待办。

## 总体目标与架构边界

建设一个可扩展的金融 Deep Research POC，先跑通一条端到端 Vertical Slice：

> 比较三家上市公司最近八个季度的收入与毛利率，解释主要变化，并检查管理层关于需求和订单的表述是否与数据一致。

必须保持以下职责边界，且最终由代码依赖关系和自动化测试强制保证：

- **Research Runtime**：统一基础设施，管理 Run / Node 状态、调度、Checkpoint、预算、重试、取消、恢复、事件和审计。
- **Research Method**：可组合的策略与能力目录，声明适用条件、输入输出合同、工具、权限、预算、质量条件和失败处理。
- **Task Router**：决策层，根据任务、能力、权限和预算选择 Recipe / Method / Topology，并记录选择理由；不执行研究、不绕过 Compiler。
- **Recipe Compiler**：把 Router 的 Proposal 编译为经过类型、依赖、权限、许可和预算检查的不可变 ResearchPlan。
- **Provider / Tool Adapter**：将具体模型、Agent Runtime 和工具接入统一合同，不把业务 Method 绑定到某个供应商。
- **Evidence / Evaluation**：保证结论可溯源、可核验，并用同等预算实验判断复杂架构是否真的更好。

依赖方向目标：

~~~text
domain
  ↑
registry       policy / capabilities
  ↑                  ↑
router          compiler
  ↑                  ↑
application  →  runtime  →  node handlers
                    ↑
          provider adapters / tool adapters
                    ↑
             storage adapters

evaluation 读取标准化的 Route / Plan / Run / Evidence / Cost 记录
~~~

实际目录可以按实现需要调整，但不能形成循环依赖；Runtime 不得反向依赖某个具体 Provider SDK，Router 不得直接调用 Tool 或启动 Agent。

---

# A. 已有设计资料与基线

这部分记录已经产生的系列文档，不代表软件实现完成。

- [x] 建立系列索引和 01–08 专题文章。
- [x] 建立 Method Registry / Skill Catalog 设计。
- [x] 建立 Task Router 两阶段路由设计。
- [x] 建立 Recipe Compiler / ResearchPlan DSL / DAG 设计。
- [x] 建立 Runtime Executor / Durable State / Checkpoint 设计。
- [x] 建立金融研究 Recipe Library 初稿。
- [x] 建立 Router Evals / Benchmarking 设计。
- [x] 建立 Provider / Tool Adapter 设计。
- [x] 建立 TypeScript POC Vertical Slice 蓝图。
- [x] 在系列索引中汇总阅读顺序、系统边界和推荐实施顺序。
- [x] 将系列入口链接回总体设计、Options 目录和 POC 文章。
- [x] 更新总体架构图，并验证 SVG 与 HTML 内嵌版本一致。
- [ ] 将所有设计假设与实际实现逐项对照；发现不一致时更新文章和 ADR。

参考资料：
- [系列总索引](./README.md)
- [01 Method Registry](./01-method-registry-and-skill-catalog.md)
- [02 Task Router](./02-task-router.md)
- [03 Recipe Compiler](./03-recipe-compiler-and-plan-dsl.md)
- [04 Runtime Executor](./04-runtime-executor-and-durable-state.md)
- [05 金融研究 Recipe](./05-financial-research-recipe-library.md)
- [06 Router Evals](./06-router-evals-and-benchmarking.md)
- [07 Provider / Tool Adapter](./07-provider-and-tool-adapters.md)
- [08 TypeScript POC 蓝图](./08-typescript-poc-implementation-blueprint.md)
- [方法、任务与拓扑总目录](../alpha-sense-like-deep-research-method-options-and-routing.md)
- [行业最佳实践与总体设计](../alpha-sense-like-deep-research-industry-best-practices.md)

# B. P0：工程骨架与领域合同

**目标：** 建立可运行、可测试的 TypeScript 基础工程，先固定核心数据合同和模块边界。P0 不接真实金融数据源，也不接多 Agent。

## B1. 工程骨架

- [~] P0-01 建立隔离的 TypeScript POC 工程目录和最小 package 配置。已提交 package.json / tsconfig.json；依赖安装尚未成功，完整验收未通过。
  - 验收：可以安装依赖、typecheck、运行测试；命令简单；没有无关依赖。
- [ ] P0-02 固定运行环境、模块规范、格式检查和测试约定。
  - 验收：本地和 CI 使用相同 Node / TypeScript 配置；失败时退出码非零。
- [ ] P0-03 建立统一配置入口和环境变量 Schema。
  - 验收：缺失或非法配置在启动前报出可定位错误；不得把密钥写入仓库。
- [ ] P0-04 建立结构化日志、Correlation ID、错误分类和错误序列化。
  - 验收：日志可按 runId / nodeId / traceId 关联；敏感配置和密钥不会进入日志。

## B2. 领域模型与 Zod 合同

- [~] P0-05 定义 ResearchRequest / Actor / SourcePolicy Schema。ResearchRequest 和 Budget Schema 已落地；Actor / SourcePolicy 细化及真实 Zod 验证待完成。
  - 验收：实体、As-of、币种、范围、证据要求、预算和自主级别有明确结构与约束。
- [ ] P0-06 定义 TaskProfile / TaskFeatureVector Schema。
  - 验收：任务类型、依赖深度、检索空间、时效性、并行性、风险和预算均可表达。
- [~] P0-07 定义 MethodManifest / Capability / ToolRequirement Schema。MethodManifest 与 CapabilityRequirement 已落地；ToolRequirement 和运行时校验待完成。
  - 验收：每个方法具有稳定 ID、版本、适用条件、排除条件、输入输出引用、权限、预算、质量和失败策略。
- [ ] P0-08 定义 Recipe / RouteProposal / RouteDecision Schema。
  - 验收：Proposal 与被批准的 Decision 区分；选择理由、拒绝备选项、假设、置信度和降级方案可追溯。
- [ ] P0-09 定义 ResearchPlan / PlanNode / Dependency / PlanBudget Schema。
  - 验收：Plan 有版本、Registry Snapshot、输入输出合同、依赖和预算；可序列化并计算稳定 Hash。
- [ ] P0-10 定义 Run / Track / Node State / RunEvent Schema。
  - 验收：状态转换合法；事件有单调序号、时间、尝试次数、输入 Hash 和工件引用。
- [ ] P0-11 定义 Evidence / Claim / MetricTrace / Artifact / Report Manifest Schema。
  - 验收：每项关键事实和计算都有来源、时间、口径、单位、数据版本和追溯引用。
- [ ] P0-12 建立统一 Schema 版本策略和兼容性测试。
  - 验收：旧版本样例能按约定读取或明确拒绝；破坏性变更必须升级版本。

## B3. 独立模块边界

- [ ] P0-13 建立 domain、registry、router、compiler、runtime、providers、tools、storage、evaluation 模块边界。
  - 验收：依赖方向明确，没有循环依赖。
- [ ] P0-14 将接口合同与实现分离，采用 Ports / Adapters。
  - 验收：核心模块只依赖接口，不直接 import OpenAI / Google / Anthropic SDK。
- [ ] P0-15 增加架构边界测试。
  - 验收：自动检测 Runtime 不依赖具体 Provider；Router 不直接执行工具；Method 不持有 Run 状态。
- [~] P0-16 建立 Mock Provider、Mock Tool 和固定测试 Fixture。已加入 Mock Method Fixture 与 6 条测试；Mock Provider / Tool 及测试执行待完成。
  - 验收：不依赖网络、API Key 或真实供应商，即可跑通核心模块测试。

**P0 完成门槛：** 类型检查、单元测试和架构边界测试通过；领域合同稳定；尚未注册的方法 / 工具不能进入执行链。

# C. P1：Method Registry 与 Capability Catalog

**目标：** 让方法从文档中的概念变成可查询、可校验、可版本化的机器可读条目。

- [~] P1-01 实现 Method Registry：已实现基础注册、查找、过滤和 Manifest Zod 校验；完整生命周期 / Capability / Policy 解析待完成。
- [ ] P1-02 实现 Skill / Tool / Method / Recipe / Plan / Run 的实体边界，避免概念混用。
- [~] P1-03 实现不可变 Registry Snapshot、版本号和内容 Hash。基础 Snapshot / SHA-256 / 深冻结已实现；测试待真实依赖环境验证。
- [ ] P1-04 实现 Method 输入输出 Schema 引用和运行时校验。
- [ ] P1-05 实现能力、权限、License、Provider 和 Tool 依赖解析。
- [ ] P1-06 实现预算、并发、超时、重试、取消和失败处理声明。
- [ ] P1-07 实现 Method 版本兼容、弃用和迁移检查。
- [ ] P1-08 实现 Progressive Disclosure：先发现摘要，再按需载入完整说明。
- [ ] P1-09 建立第一批 8–12 个可运行基础 Method，而不是一次性实现整个目录。
- [~] P1-10 建立 Registry 测试：已编写重复 ID、无效 Manifest、Snapshot 顺序稳定性和不可变性测试；缺失能力 / 权限 / 弃用版本用例及实际执行待完成。
- [ ] P1-11 建立 Method 执行记录与 Registry Snapshot 绑定。
- [ ] P1-12 输出 Registry 清单和可审计变更记录。

**P1 完成门槛：** Router 只能看到经过注册和能力筛选的方法；相同 Snapshot 可重现相同方法定义。

# D. P2：Task Router V1

**目标：** 规则优先、模型辅助、结构化输出、可解释、可验证；Router 只做决策。

- [ ] P2-01 实现确定性 Feature Extractor。
- [ ] P2-02 实现 Rule-based Pre-router：简单查询、财务计算、固定模板、批量 Grid、增量更新。
- [ ] P2-03 定义硬约束优先级：用户范围、权限、License、As-of、可用工具和预算不能被模型覆盖。
- [ ] P2-04 实现 LLM Planner Provider Port，输出结构化 Route Proposal。
- [ ] P2-05 对模型输出执行 Zod 校验和 Registry / Capability / Policy 校验。
- [ ] P2-06 实现 Route Decision：选中方案、理由、拒绝方案、假设、风险和置信度。
- [ ] P2-07 实现 Clarification Gate：重大歧义不能被模型擅自补全。
- [ ] P2-08 实现 Fallback：模型不可用、低置信度或能力不匹配时回退到确定性方案或请求澄清。
- [ ] P2-09 实现路由审计记录和可重放输入。
- [ ] P2-10 建立 Router 单元测试与错误样例集。
- [ ] P2-11 测试简单查询不会被过度路由到 Multi-agent / Map-Reduce。
- [ ] P2-12 测试复杂多源、多实体任务不会被错误降级为单步查询。

**P2 完成门槛：** 同一个请求和同一个能力 Snapshot 能产生可追溯决策；模型只能提出建议，不能绕过校验直接执行。

# E. P3：Recipe Compiler 与 ResearchPlan DAG

**目标：** 把 Router 的方法组合编译成合法、不可变、有预算的执行计划。

- [ ] P3-01 定义 Recipe Template 和 Recipe Parameter Schema。
- [ ] P3-02 实现 Recipe 实例化与 Plan DSL Parser。
- [ ] P3-03 实现 Method / Tool ID 与 Registry Snapshot 解析。
- [ ] P3-04 实现 Node 输入输出 Schema 类型兼容检查。
- [ ] P3-05 实现 DAG 依赖校验、环检测和拓扑排序。
- [ ] P3-06 实现 ACL / License / Tenant / Data Policy 编译期检查。
- [ ] P3-07 实现全局、Track、Node 三级预算分配和约束检查。
- [ ] P3-08 实现并发组、执行拓扑、重试和 Stop Policy 编译。
- [ ] P3-09 实现 Plan Freeze、版本号、稳定 Hash 和 Registry Snapshot 绑定。
- [ ] P3-10 实现动态 Plan Revision：保留已完成节点，只重算失效下游。
- [ ] P3-11 建立非法依赖、类型不匹配、权限缺失、预算超限和环路测试。
- [ ] P3-12 建立 Plan 可视化 / 导出能力，便于研究员检查。

**P3 完成门槛：** 无法通过 Compiler 的 Plan 不能被 Executor 启动；相同输入与 Snapshot 可产生可验证的 Plan Hash。

# F. P4：Research Runtime 与 Durable Executor

**目标：** Runtime 是独立基础设施，可靠执行已编译的 Plan，不承担研究策略选择。

- [ ] P4-01 实现 Run / Track / Node 状态机及合法状态迁移。
- [ ] P4-02 实现事件追加、序号控制、状态投影和并发条件写入。
- [ ] P4-03 实现 DAG Scheduler、Fan-out / Fan-in 和并发上限。
- [ ] P4-04 实现标准 Node Handler Registry 和 Handler 生命周期。
- [ ] P4-05 实现幂等 Key、Input Hash、输出去重和安全重试。
- [ ] P4-06 实现 Checkpoint 保存、进程重启恢复和节点级恢复。
- [ ] P4-07 实现原子预算预留、结算、释放和全局限额。
- [ ] P4-08 实现 Timeout、Backoff、Retry、Cancel 和超限终止。
- [ ] P4-09 实现 Pause / Resume / Steer。
- [ ] P4-10 实现 Partial Result、Unresolved 和关键节点失败处理。
- [ ] P4-11 实现动态 Re-route / Re-plan，并保留 Plan Revision 历史。
- [ ] P4-12 实现 Run Trace、事件查询、运行状态订阅和审计导出。
- [ ] P4-13 实现并发 Worker 竞争、重复消息、进程崩溃和恢复测试。
- [ ] P4-14 实现端到端 Mock Workflow，覆盖成功、失败、暂停、恢复和预算耗尽。

## F1. 存储与持久化适配器

- [ ] F1-01 明确控制面存储与分析存储边界。
- [ ] F1-02 实现 Run / Event / Lock / Budget 等事务型控制数据存储。
- [ ] F1-03 实现 S3 Artifact Store：原始文件、证据、快照、Checkpoint 和报告。
- [ ] F1-04 实现 DuckDB 分析读取层：财务事实、标准化数据和批量计算。
- [ ] F1-05 实现对象 Hash、不可变路径、版本和读写校验。
- [ ] F1-06 实现数据保留、删除、加密、访问控制和审计策略。
- [ ] F1-07 验证 DuckDB 不承担多 Worker 共享事务状态或分布式锁职责。

**P4 完成门槛：** 杀掉进程后可恢复；重复执行不会重复扣费或产生重复工件；预算和状态更新具备并发安全性。

# G. P5：Evidence、Financial Data 与首条金融 Vertical Slice

**目标：** 让报告中的数字、事实和观点可以追溯、核验和重放。

## G1. Evidence / Claim / Metric Trace

- [ ] G1-01 实现统一 Evidence Record 和来源元数据。
- [ ] G1-02 实现 Claim 与 Evidence 的支持、反驳、限定和未知关系。
- [ ] G1-03 实现引用定位：URL / 文件 / 页码 / 段落 / XBRL Fact。
- [ ] G1-04 实现 Financial Metric Definition、单位、币种、期间和分母标准化。
- [ ] G1-05 实现 Metric Trace：输入 Fact、公式、版本、输出数值和校验结果。
- [ ] G1-06 实现来源冲突识别和 Reconciliation。
- [ ] G1-07 区分 supported、contradicted、unverified、not disclosed、not applicable、not searched、source unavailable。
- [ ] G1-08 实现报告引用完整性、数值一致性和期间一致性验证。
- [ ] G1-09 保证模型不能直接覆盖确定性工具生成的财务数值。
- [ ] G1-10 实现报告快照和证据清单导出。

## G2. 数据与金融计算

- [ ] G2-01 实现 Entity Resolution：Ticker、CIK、公司主体、子公司和别名。
- [ ] G2-02 实现 As-of / Point-in-Time Source Policy。
- [ ] G2-03 建立 SEC / XBRL 等可授权基础数据 Source Adapter。
- [ ] G2-04 建立 Investor Relations / Filing / Transcript 文档 Adapter，并明确访问与许可限制。
- [ ] G2-05 实现财务数据落地、单位规范化、币种转换和期间对齐。
- [ ] G2-06 实现 DuckDB 查询与确定性财务计算。
- [ ] G2-07 实现收入、毛利率、YoY / QoQ 和趋势计算。
- [ ] G2-08 实现缺失值、重述、非日历财年和口径变更处理。
- [ ] G2-09 实现管理层表述的结构化抽取，并绑定原文 Evidence。
- [ ] G2-10 实现数字与管理层叙述的差异分析和待核实项生成。

## G3. 首条端到端 Vertical Slice

- [ ] G3-01 实现三家公司、八个季度的 ResearchRequest。
- [ ] G3-02 实现 Entity Resolve 与 As-of Snapshot。
- [ ] G3-03 实现财务数据 Retrieval 和标准化。
- [ ] G3-04 实现确定性 Metric Compute。
- [ ] G3-05 实现按公司 / 季度 Fan-out 的披露资料检索。
- [ ] G3-06 实现需求、订单、定价、库存和指引信号抽取。
- [ ] G3-07 实现跨公司比较和 Claim 汇总。
- [ ] G3-08 实现 Evidence / Numeric / Period / Coverage Validation。
- [ ] G3-09 实现 Markdown / JSON 报告与 Unresolved 附录。
- [ ] G3-10 实现完整 Run Replay 和报告重建测试。

**P5 完成门槛：** 首条 Vertical Slice 能在 Mock 数据上完整运行；接入真实来源后不改变核心 Domain / Method / Runtime 合同；报告中的关键数字和 Claims 均可追溯。

# H. P6：Provider 与 Tool Adapters

**目标：** 可替换模型、Agent Runtime 和工具提供方，业务方法不绑定供应商。

- [ ] H1-01 实现 Model Provider Port：Structured Output、Token / Cost、超时和错误合同。
- [ ] H1-02 实现 Agent Runtime Port：启动、事件、暂停、恢复、取消和结果标准化。
- [ ] H1-03 实现 Tool Adapter Port：Search、Fetch、Read、SQL、Entity 和 Evidence。
- [ ] H1-04 实现 Provider Capability Manifest 和运行时能力协商。
- [ ] H1-05 实现 Mock Provider / Tool 的稳定测试适配器。
- [ ] H1-06 实现 OpenAI Model Adapter。
- [ ] H1-07 评估并实现 OpenAI Responses Agent / Multi-agent Adapter（仅在能力和实验收益成立时）。
- [ ] H1-08 评估并实现 Google / Anthropic 等替代 Model 或托管研究 Provider。
- [ ] H1-09 实现 Provider 选择、超时降级、Fallback 和成本上限。
- [ ] H1-10 验证替换 Provider 不改变 Method ID、Recipe、Evidence Contract 和金融语义。
- [ ] H1-11 实现 Tool 权限、License、租户隔离和 Prompt Injection 防护。
- [ ] H1-12 实现 Provider / Tool Adapter 合同测试和故障注入测试。

**P6 完成门槛：** 至少有一个真实 Model Adapter 和一套 Mock Adapter；替换 Provider 不要求修改 Router / Compiler / Runtime 核心代码。

# I. P7：Router Evals 与架构对比实验

**目标：** 证明方法选择有实际收益，不能只比较报告是否写得流畅。

- [ ] I1-01 定义版本化 Gold Dataset Schema 和标注流程。
- [ ] I1-02 建立覆盖简单查询、财务计算、多实体比较、事件调查和开放式研究的任务集。
- [ ] I1-03 定义 Task Classification 指标。
- [ ] I1-04 定义 Method Selection / Topology / Over-research / Under-research 指标。
- [ ] I1-05 定义 Retrieval Coverage、Stop Quality 和 Source Diversity 指标。
- [ ] I1-06 定义 Citation Precision、Numeric Accuracy、Conflict Recall 和 Claim Support 指标。
- [ ] I1-07 定义成本、Token、Tool Call、Wall Time 和 Recovery 指标。
- [ ] I1-08 实现 Single Agent baseline。
- [ ] I1-09 实现 Fixed Workflow baseline。
- [ ] I1-10 实现 Map-Reduce baseline。
- [ ] I1-11 实现 Multi-agent baseline。
- [ ] I1-12 确保同一输入、相同来源、相同权限和相同预算上限。
- [ ] I1-13 实现 Code Judge、Evidence Judge、Rubric Judge 和人工仲裁工作流。
- [ ] I1-14 将失败样例回流 Router Rules、Method Applicability 和 Recipe。
- [ ] I1-15 生成质量 / 成本 / 延迟 Pareto 对比报告。
- [ ] I1-16 建立回归评测门槛，防止后续改动降低质量。

**基准与许可注意事项：**
- [ ] I1-17 核查 FinanceGym、FinSearchComp、DeepSearchQA 等数据集的当前许可、使用条件和商业可用性。
- [ ] I1-18 无法用于商业场景的数据集只作为合规允许的研究参考，不进入商业训练 / 产品数据。
- [ ] I1-19 为自建测试集保存来源、As-of、标注者、Rubric 和使用许可。

**P7 完成门槛：** 五类执行架构在相同任务与预算下完成可复现实验；结论同时报告质量、成本、延迟和失败类型。

# J. P8：运行、安全与产品化

- [ ] J-01 实现认证、Tenant 隔离、Actor / Role / Permission。
- [ ] J-02 实现 Source ACL、License Policy 和数据保留政策。
- [ ] J-03 实现外部文档 / 网页 Prompt Injection 隔离。
- [ ] J-04 实现密钥托管、轮换、审计和最小权限。
- [ ] J-05 实现速率限制、并发限制、预算熔断和成本告警。
- [ ] J-06 实现指标、日志、Trace、错误率和资源使用监控。
- [ ] J-07 实现运行中查看、暂停、恢复、取消和人工审批的 API / UI。
- [ ] J-08 实现报告版本、工件下载、分享和访问审计。
- [ ] J-09 实现数据库备份、对象存储生命周期和灾难恢复演练。
- [ ] J-10 实现 CI：类型检查、单元测试、集成测试、架构测试和安全检查。
- [ ] J-11 建立部署、升级、迁移、回滚和运行手册。
- [ ] J-12 完成端到端故障演练与安全验收。

# K. P9：逐步扩展 Method / Workflow / Retrieval Library

**原则：** 不以目录数量为交付指标。只有当 Router / Evals 证明新增方法有明确适用范围和质量收益，才加入 Registry。

- [ ] K-01 将现有 20 种 Task Archetype 转成机器可读任务定义。
- [ ] K-02 为每种 Task 定义必要输入、输出、Done Criteria 和排除条件。
- [ ] K-03 将现有 18 种 Workflow / Decomposition Method 按优先级实现。
- [ ] K-04 为每种 Workflow 定义 DAG 模板、并发语义、错误策略和停止条件。
- [ ] K-05 将现有 20 种 Retrieval Method 按 Source / Search Space / Coverage 需求实现。
- [ ] K-06 为每种 Retrieval 定义工具能力、License、预算、去重和质量指标。
- [ ] K-07 完成 Earnings Review Recipe。
- [ ] K-08 完成 Peer / Industry Comparison Recipe。
- [ ] K-09 完成 Thesis Validation / Delta Recipe。
- [ ] K-10 完成 Valuation Recipe。
- [ ] K-11 完成 Forecast / Scenario Recipe。
- [ ] K-12 完成 Credit / Liquidity Risk Recipe。
- [ ] K-13 完成 M&A / Event Reconstruction Recipe。
- [ ] K-14 完成 Supply Chain / Customer Exposure Recipe。
- [ ] K-15 完成 Watchlist / Thesis Delta Recipe。
- [ ] K-16 为每个新增 Method / Recipe 增加 Registry Test、Router Eval 和端到端回归用例。

# L. 实施节奏与当前进度

按依赖关系严格推进，不跳过基础层直接扩充 Agent 数量：

| 阶段 | 范围 | 状态 | 完成标准 |
|---|---|---|---|
| 设计基线 | A | [x] | 系列文档和总体边界已建立 |
| P0 | B | [~] | 工程与基础 Schema 已起步；依赖安装和完整验证未完成 |
| P1 | C | [~] | Registry 基础实现已写入；测试未运行 |
| P2 | D | [ ] | Router V1 可解释、可校验、可回放 |
| P3 | E | [ ] | Compiler 可输出不可变、合法的 DAG Plan |
| P4 | F | [ ] | Executor 可持久化执行、恢复和预算控制 |
| P5 | G | [ ] | Evidence 完整并跑通金融 Vertical Slice |
| P6 | H | [ ] | Provider / Tool 可插拔 |
| P7 | I | [ ] | 同等预算基准实验完成 |
| P8 | J | [ ] | 安全、可观测、可部署 |
| P9 | K | [ ] | 按评测收益逐步扩展方法库 |

## 当前执行队列

1. [~] P0-01：TypeScript POC 工程目录已建立；npm 安装在当前执行环境超时，完整依赖安装和验证未完成。
2. [~] P0-05：ResearchRequest / Budget 等基础 Zod Schema 已写入，待真实依赖安装后执行测试并补齐 Actor / SourcePolicy。
3. [~] P0-07：MethodManifest / CapabilityRequirement Schema 已写入，待补充 ToolRequirement 和能力校验。
4. [ ] P0-13：落地完整模块边界和依赖方向。
5. [~] P0-16：Mock Method Fixture 与测试已写入，Mock Provider / Tool 和测试执行待完成。

## 本轮已提交的实现文件

- poc/package.json、poc/tsconfig.json、poc/README.md
- poc/src/domain/schemas.ts：基础 ResearchRequest、Budget、MethodManifest、RouteDecision、ResearchPlan、Run / Node State、RunEvent Schema。
- poc/src/registry/method-registry.ts：注册、查询、过滤、去重、版本选择、不可变 Snapshot 和 SHA-256 Hash。
- poc/src/testing/mock-manifests.ts、poc/test/registry.test.ts：财务趋势 Method Fixture 和 6 条测试。

验证记录：使用临时类型声明桩执行 TypeScript 静态语法检查通过；这不等于真实 Zod 类型检查或运行时测试。当前环境 npm install 超时，因此未将测试标记为通过。

## 变更记录

| 日期 | 任务 | 结果 | 验证 / Commit |
|---|---|---|---|
| 2026-12-26 | 建立本 Checklist | 已提交 | 24b31a797faf4f43dc4843914c301e4f8cdafa75 |
| 2026-12-26 | POC 工程、基础 Schema、Method Registry 和测试骨架 | 已提交；验证未完成 | d98aff04c16f25c07034b40c7a9619fc93d1314f |


## 变更记录

| 日期 | 任务 | 结果 | 验证 / Commit |
|---|---|---|---|
| 2026-12-26 | 建立本 Checklist | 待提交 | 本文件 |

---
title: "Deep Research 生产落地系列 09：Deep Agents 生产架构与职责边界"
date: 2026-12-26
description: "把 LangChain Deep Agents 的 Harness、Skills、Subagents、Middleware 和 LangGraph 持久化能力映射到金融研究架构，明确哪些能力直接复用、哪些属于业务方法。"
tags: [Deep Research, Deep Agents, LangChain, LangGraph, Architecture]
---

# Deep Agents 生产架构与职责边界

## 1. 先选择合适的抽象层

LangChain 生态不是单一的 Agent 框架。需要区分：

| 层 | 核心责任 | 在本系列中的定位 |
|---|---|---|
| LangChain | 模型、工具、Agent Loop 及集成抽象 | Model / Tool Integration |
| LangGraph | 有状态图执行、Checkpoint、Streaming、Interrupt | 底层 Runtime |
| Deep Agents | 带规划、文件系统、上下文管理和委派能力的 Agent Harness | 本 首期采用的主要框架 |
| LangSmith | Trace、观察、Evaluation、Dataset 和实验对比 | Observability / Evaluation |

Deep Agents 是建立在 LangChain 和 LangGraph 之上的 Agent Harness。它提供面向多步骤任务的默认能力和可扩展 Middleware，而不是替金融应用定义研究目标、证据标准和财务语义。

官方文档同时提供 Python 与 JavaScript / TypeScript SDK。本系列首期业务落地 采用 JavaScript / TypeScript SDK 作为主要研究入口；本文重点是架构和实验，不要求构建完整代码项目。

参考：[Deep Agents Overview](https://docs.langchain.com/oss/javascript/deepagents/overview)、[Runtimes, Frameworks, and Harnesses](https://docs.langchain.com/oss/javascript/concepts/products)。

## 2. 框架能力映射

| Deep Agents 能力 | 能解决什么 | 金融研究中的用途 | 仍需业务侧定义 |
|---|---|---|---|
| Agent Loop / Supervisor | 规划、工具调用、整合结果 | 理解请求、选择研究步骤、整合 Memo | Task Archetype、路由规则和决策 Rubric |
| Skills | 按需加载专业指令和参考资料 | Earnings Review、Peer Analysis、Evidence Review | 研究方法、输入输出、完成条件 |
| Subagents | 隔离上下文，委派独立任务 | 分公司研究、来源调查、独立反方审查 | 分工边界、输出合同和预算 |
| Virtual Filesystem | 保存、读取、搜索中间资料 | Source Inventory、Evidence、Claims 和草稿 | 哪些工件属于权威来源、如何版本化 |
| Context Management | 摘要、卸载大结果、管理上下文 | 长财报和多轮研究 | 研究需要保留的关键事实和来源定位 |
| Tools / MCP | 连接外部系统和数据 | SEC / IR、文件、S3、DuckDB、搜索 | ACL、License、As-of、只读权限和数据口径 |
| Human-in-the-loop | 在关键节点暂停并等待人工 | 研究范围确认、重要冲突、最终发布 | 哪些决策必须由研究员批准 |
| LangGraph Checkpointer | Thread 状态持久化和恢复 | 长任务恢复、交互中断、调试 | 金融 Evidence 与业务档案的长期存储 |
| LangSmith | Trace、Dataset、Experiment | 比较路由、Skills 和 Subagents | 专家 Rubric、真实数值校验和质量门槛 |

关键判断：框架提供的是执行能力，不是研究正确性。金融研究真正的壁垒仍然是来源质量、时间口径、指标定义、证据关联和判断规则。

## 3. 将原来的五项核心设计映射到 Deep Agents

### 3.1 Method Registry → Method Catalog + Skills

不开发独立 Registry 服务。先维护一个轻量目录：

- Method Catalog：用 Markdown 表格描述方法 ID、用途、适用条件、输入、输出、证据要求、失败模式和预算提示。
- Skills：将经常复用的方法封装成 Agent Skills，包含 SKILL.md、参考资料和必要模板。
- Tools：把查询、读取、计算和检索作为独立、受控的工具，而不是塞进 Skill 文本。
- Recipes：组合多个 Skill 和工具的研究流程模板。

一个 Skill 可以使用多个 Method；一个 Method 也可以被多个 Skill 复用。不要为了概念完整而把每个微小动作都做成 Skill。

### 3.2 Task Router → Deterministic Pre-router + Deep Agents Supervisor

路由分为两种职责：

1. **确定性预路由**：在 Agent 启动前整理用户明确的实体、期间、As-of、来源范围、预算和输出格式，并做最基本的工具可用性检查。
2. **Supervisor 研究决策**：识别任务类型，提出研究步骤、Skill、Subagent 和验证方式，并解释选择理由。

Supervisor 的建议不是权限授权。用户硬约束、来源许可、数据访问和预算限制必须由工具或应用侧控制，不能由 Prompt 覆盖。

结构化决策记录建议保留：

- Task Archetype；
- Scope / As-of / Source Policy；
- Selected Skills / Methods；
- 是否委派 Subagents 及委派原因；
- 研究步骤与预期工件；
- 预算和停止条件；
- 被拒绝的替代方案与原因；
- 未解决的歧义和需人工批准事项。

### 3.3 Recipe Compiler → Versioned Recipe + Reviewable Plan

当前不需要自研 Recipe DSL 或编译器。先用 Markdown Recipe 表达：

- 研究目标和范围；
- 前置条件；
- 步骤和依赖；
- 每一步的输入、输出和完成条件；
- 可并行步骤；
- 必需 Evidence；
- 预算提示和 Stop Condition。

Supervisor 可以将 Recipe 转成实际任务清单，也可以根据未知发现提出调整。若任务要求完全确定的 DAG、严格执行顺序或复杂恢复，再研究显式 LangGraph Graph；不能因为理论上存在 DAG 就预先建设通用编译器。

### 3.4 Runtime Executor → Deep Agents + LangGraph

首期采用 Deep Agents 已有的 Agent Harness 和 LangGraph 能力：

- Agent Loop / Subagents：执行研究任务和委派；
- Middleware：按需扩展工具、上下文和审批行为；
- Virtual Filesystem / Backend：管理过程工件；
- Checkpointer：保存 Thread 的图状态；
- Interrupt：在人审或补充输入时暂停；
- Streaming：观察执行过程；
- LangSmith：查看 Trace 和错误路径。

不要复制实现已有的 Subagent、Checkpoint、Interrupt、Streaming 和上下文管理能力。

但是，不要混淆以下三类数据：

- Thread / Checkpoint：某次 Agent 对话和运行的状态；
- Research Artifacts：某次研究产生的文件、表格、报告和分析工件；
- Authoritative Evidence / Financial Data：来自原始来源或确定性数据层的事实。

后两类不应只存于 Agent Memory。内部业务试用 可用 S3 / Parquet / DuckDB 和版本化文件保存；未来再按需求选择专门存储。

### 3.5 Router Evals → LangSmith + Financial Research Rubric

LangSmith 用于：

- 保存 Agent 和 Subagent Trace；
- 建立小型 Dataset；
- 运行离线 Evaluation；
- 比较 Prompt / Skill / Agent 配置；
- 追踪 Token、延迟和工具行为；
- 把失败样例纳入回归。

金融研究 Rubric 仍需自定义，至少检查 Evidence Coverage、Citation Support、Numeric Accuracy、As-of、Contradiction Handling 和研究员可用性。单纯的 LLM-as-Judge 不足以验证关键财务数字。

## 4. 建议的最小架构

~~~mermaid
flowchart TB
  U[Research Request] --> G[Scope / Policy Preflight]
  G --> DA[Deep Agents Supervisor]
  DA --> SK[Skills / Method Catalog]
  DA --> SA[Specialist Subagents]
  SK --> TL[Tools / MCP]
  SA --> TL
  TL --> D1[Source Files / S3]
  TL --> D2[Financial Data / DuckDB]
  DA --> WF[Virtual Filesystem / Research Artifacts]
  DA --> LG[LangGraph State / Checkpointer / Interrupt]
  DA --> LS[LangSmith Traces / Evaluations]
  WF --> H[Human Review / Research Memo]
~~~

架构中没有单独的自建 Runtime、Scheduler、Registry 服务或 DAG Compiler。内部业务试用 只需要验证框架已有能力是否覆盖真实研究流程。

## 5. 哪些应由框架提供，哪些由业务方法提供

### 优先交给 Deep Agents / LangGraph

- Agent Loop、Supervisor 和 Subagent 委派；
- 上下文管理、文件工具和可插拔 Backend；
- Skills 的渐进式加载；
- 基础任务计划（按需启用）；
- 状态、Checkpoint、Streaming、Interrupt 和恢复；
- 可扩展 Middleware 与工具集成。

### 必须由金融研究业务定义

- 公司、证券、期间和 Entity Resolution；
- As-of / Point-in-Time 数据约束；
- 财务指标、单位、币种、期间和公式；
- Source License、数据访问范围和权威来源；
- Evidence、Claim、反证、来源冲突和不确定性；
- Earnings、Peer、Valuation、Forecast 等研究 Recipe；
- 报告质量 Rubric、研究深度和 Stop Condition。

### 首期业务阶段先不建设

- 通用 Method Registry 数据库；
- 通用 Plan DSL / Compiler；
- 自建 Agent Runtime / Scheduler；
- 全面的 Provider Adapter 生态；
- 分布式事务预算控制；
- 全量金融数据平台和生产级 UI。

## 6. 选择 SDK 还是 Managed Agents

Deep Agents 提供自托管 SDK 和 LangSmith Managed Agents 两种运行方式。对当前研究型 内部业务试用，建议先用 SDK：

- 便于理解真实 Harness 的配置、Skills、Tools、Subagents 和 Backend；
- 可以控制数据路径和实验变量；
- 不需要先决定托管部署和组织级运行方式。

Managed Agents 可作为后续部署评估项。其 Beta / Preview 状态和可用能力应以实际使用时官方文档为准，不能仅根据概念设计承诺生产可用性。

## 7. 框架限制与安全注意

- Deep Agents 的文件系统权限规则与 Sandbox 的命令执行边界不是一回事；不能假设限制文件路径就自动限制了任意 Shell 命令。
- Subagent 的上下文隔离不是数据隔离；工具端仍须执行 ACL、Tenant、License 和 As-of 约束。
- 子 Agent 结果需要主 Agent 或 Reviewer 审核；并行不意味着独立事实已经得到交叉验证。
- Checkpoint 保存的是运行状态，不会自动生成业务所需的 Evidence / Metric Trace。
- Skill 是按需加载的指令包，不是安全边界；权限控制必须在 Tool / Data Access 层实施。
- Task Planning 是可选 Middleware；不要假设所有版本或默认配置都自动提供同样的 To-do 工具。

## 8. 需要通过 内部业务试用 回答的问题

- Skills 是否比长 Prompt 更易维护，是否能提高正确加载率？
- 固定专家 Subagents 与动态 Subagents 哪种更稳定？
- 哪些金融研究步骤真正可以并行？
- Agent 文件系统是否足以管理研究过程工件？哪些需要外部存储？
- Checkpointer 能否满足 内部业务试用 中断与恢复需求？
- LangSmith 是否能清楚定位重复检索、工具失败、错误路由和成本来源？
- 哪些不足必须通过自定义 LangGraph Graph 补足？

## 参考

- [Deep Agents Overview — JavaScript](https://docs.langchain.com/oss/javascript/deepagents/overview)
- [Deep Agents Customization — JavaScript](https://docs.langchain.com/oss/javascript/deepagents/customization)
- [Deep Agents Skills](https://docs.langchain.com/oss/javascript/deepagents/skills)
- [Deep Agents Subagents](https://docs.langchain.com/oss/javascript/deepagents/subagents)
- [Deep Agents Task Planning](https://docs.langchain.com/oss/javascript/deepagents/task-planning)
- [LangGraph Checkpointers — JavaScript](https://docs.langchain.com/oss/javascript/langgraph/checkpointers)
- [LangSmith Evaluation Types](https://docs.langchain.com/langsmith/evaluation-types)

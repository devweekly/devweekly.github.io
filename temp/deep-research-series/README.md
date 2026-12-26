---
title: "Deep Research 方法与 POC 系列：总索引"
date: 2026-12-26
description: "以 LangChain Deep Agents 为基础框架，研究金融 Deep Research 的架构、方法、Skills、路由、研究流程与评估，并通过轻量 POC 验证。"
tags: [AI, Deep Research, Deep Agents, Finance, Architecture, Series]
---

# Deep Research 方法与 POC 系列：总索引

本系列承接 [金融 Deep Research：完整 Options、研究方法论与业界最佳实践](../alpha-sense-like-deep-research-industry-best-practices.md) 和 [金融 Deep Research：方法 Options、任务路由与执行策略目录](../alpha-sense-like-deep-research-method-options-and-routing.md)，但当前实施路线已明确收敛为：**以 LangChain Deep Agents 为主要 Agent 框架，重点做架构研究、方法论文章和轻量 POC，不开发生产级通用 Runtime。**

**总 Checklist：** [IMPLEMENTATION-CHECKLIST.md](./IMPLEMENTATION-CHECKLIST.md)（文件名沿用，内容已改为研究与 POC 跟踪，不代表软件工程任务清单）。

**POC 工作区：** [poc/README.md](./poc/README.md)。已有 [Method Catalog](./poc/method-catalog.md)、[Routing Policy](./poc/routing-policy.md)、[Supervisor Prompt](./poc/prompts/supervisor.md)、[Subagent 角色 Prompt](./poc/prompts/subagent-roles.md)、[Skills 样例](./poc/skills/README.md)、[Earnings Review Recipe](./poc/recipes/earnings-review.md)、[Peer Comparison Recipe](./poc/recipes/peer-comparison.md)、[实验矩阵](./poc/experiment-matrix.md)、[评分 Rubric](./poc/evaluation-rubric.md) 和 [Scenario 模板](./poc/research-scope-template.md)；实际运行结果待后续实验填写。架构决策见 [ADR-001](./decisions/ADR-001-deep-agents-as-primary-harness.md) 与 [ADR-002](./decisions/ADR-002-no-custom-runtime-or-compiler-for-poc.md)。

## 当前架构决策

**Deep Agents 提供 Agent Harness；Research Method 是策略目录；Task Router 是选择方法的决策职责。**

- Deep Agents 提供 Agent Loop、Skills、Subagents、虚拟文件系统、上下文管理和人工审批等已有能力。
- LangGraph 是 Deep Agents 底层的运行时，负责 State、Checkpoint、Streaming、Interrupt 等能力。
- Research Method 描述如何完成研究子任务；Skill 是将方法、指令、参考资料和工具使用说明打包为按需加载的能力。
- Task Router 由确定性预路由与 Deep Agents Supervisor 配合完成，不另建通用路由服务。
- Recipe 是可阅读、可审阅、可版本化的研究流程模板；POC 阶段不开发通用 DSL / DAG Compiler。
- 金融证据、财务指标、As-of 和来源许可仍属于业务方法与数据工具的责任，不能交给 Agent Memory 或模型自由判断。
- LangSmith 负责 Trace 与 Evaluation；S3 / DuckDB 负责研究资料和确定性数据分析，不替代 Agent Runtime。

**当前架构图：** [SVG](../deep-research-industry-architecture.svg) · [HTML 交互/浏览版](../deep-research-industry-architecture.html)。

## 系列文章

| 顺序 | 文章 | 解决的问题 | 主要交付 |
|---|---|---|---|
| 00 | [总索引](./README.md) | 系列如何阅读与跟踪 | 架构边界、任务路线 |
| 01 | [Method Catalog 与 Deep Agents Skills](./01-method-registry-and-skill-catalog.md) | 如何把研究方法组织成可发现、可复用的 Skills？ | Method / Skill / Tool / Recipe 边界 |
| 02 | [Task Router 与 Supervisor](./02-task-router.md) | 如何选择研究策略并解释为什么？ | 规则预路由、Supervisor、决策记录 |
| 03 | [Recipe 与 Research Plan](./03-recipe-compiler-and-plan-dsl.md) | 如何表达研究步骤、依赖和停止条件？ | Recipe 模板、可审阅计划、轻量校验 |
| 04 | [Deep Agents Runtime 与持久化](./04-runtime-executor-and-durable-state.md) | 哪些执行能力由框架提供，哪些属于业务侧？ | Harness / LangGraph 映射、持久化边界 |
| 05 | [金融研究 Recipe Library](./05-financial-research-recipe-library.md) | 不同金融研究任务如何拆解？ | Earnings、Peer、Thesis、Valuation 等研究模板 |
| 06 | [Research Evals 与金融研究基准](./06-router-evals-and-benchmarking.md) | 如何用相同任务和预算验证研究方法？ | LangSmith 实验设计、Rubric、指标 |
| 07 | [模型与工具集成策略](./07-provider-and-tool-adapters.md) | Deep Agents 如何接入模型、MCP 和数据工具？ | LangChain / MCP 接入与替换边界 |
| 08 | [金融研究轻量 POC 方案](./08-financial-research-lightweight-poc.md) | 如何用最少实验验证整套架构？ | POC 场景、对照组、数据、评分 |
| 09 | [Deep Agents 框架与研究架构映射](./09-deep-agents-framework-mapping.md) | 为什么选 Deep Agents，如何映射原有五层设计？ | 框架能力矩阵、架构图、取舍 |

## 推荐阅读路径

- 先理解框架：09 → 01 → 02 → 03 → 04。
- 先看金融研究方法：05 → 01 → 02 → 03。
- 设计和执行 POC：08 → 06，再回到 02 / 05 更新方法。
- 深入了解数据和模型接入：07 → 04。

## POC 顺序

1. 固定一个小型金融研究问题、公司集合、期间、As-of 和来源。
2. 建立 Single Deep Agent Baseline。
3. 加入 2–3 个 Skills，比较 Skill 渐进加载与长 Prompt。
4. 对比固定 Subagents、动态委派与单 Agent。
5. 用 DuckDB 核对关键数值、用原始文件核对 Claim 与引用。
6. 用 LangSmith Trace 和小型 Rubric 比较质量、成本、时延与失败类型。
7. 根据证据更新 Skills、Recipe 和 Router Rules。

## 不在当前范围内

本系列现阶段不实现自研通用 Method Registry 服务、Task Router 服务、Recipe DSL / Compiler、Scheduler、Event Store、分布式 Budget Controller、Provider Adapter 平台和完整生产 UI。上述设计可以作为未来扩展参考，但只有轻量 POC 证明存在真实缺口时才考虑新增复杂度。

## 设计资料

- [总体设计与基础 Options](../alpha-sense-like-deep-research-industry-best-practices.md)
- [方法选项与路由总目录](../alpha-sense-like-deep-research-method-options-and-routing.md)
- [Deep Agents 官方概览（JavaScript）](https://docs.langchain.com/oss/javascript/deepagents/overview)
- [Deep Agents 自定义与 Middleware](https://docs.langchain.com/oss/javascript/deepagents/customization)
- [LangGraph Checkpointers（JavaScript）](https://docs.langchain.com/oss/javascript/langgraph/checkpointers)
- [LangSmith Evaluation Types](https://docs.langchain.com/langsmith/evaluation-types)

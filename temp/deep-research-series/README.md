---
title: "Deep Research 方法与实现系列：总索引"
date: 2026-12-26
description: "从任务分类、方法注册、路由、计划编译、持久化执行、金融 Recipe 到评估，构建可组合的 Research Runtime。"
tags: [AI, Deep Research, Finance, Architecture, Series]
---

# Deep Research 方法与实现系列：总索引

本系列承接 [金融 Deep Research：完整 Options、研究方法论与业界最佳实践](../alpha-sense-like-deep-research-industry-best-practices.md) 和 [金融 Deep Research：方法 Options、任务路由与执行策略目录](../alpha-sense-like-deep-research-method-options-and-routing.md)，把大文档拆成可独立阅读、可逐步实现的专题。

## 工程实施进度

**实施总 Checklist：** [IMPLEMENTATION-CHECKLIST.md](./IMPLEMENTATION-CHECKLIST.md)

**参考实现 POC：** [poc/README.md](./poc/README.md)。当前工程正在从 P0 基础合同开始实施；完成状态以 Checklist 的验收结果为准。

目前 01–08 篇是架构设计与 POC 蓝图，不代表对应模块已经完成代码实现。请以 Checklist 中的工程验收状态为准；只有代码、测试和验收全部完成才会标记为完成。

当前执行顺序：P0 工程骨架与领域合同 → P1 Method Registry → P2 Task Router → P3 Recipe Compiler → P4 Runtime Executor → P5 金融 Vertical Slice → P6 Provider / Tool Adapter → P7 Evals → P8 产品化 → P9 方法库扩展。

## 核心设计

**Research Runtime 统一，Research Method 可组合，Task Router 可解释，Recipe Compiler 负责编译，Executor 负责持久化运行，Evals 决定是否值得升级复杂度。**

不要将全部能力塞进一个万能 Agent，也不要为每种任务复制一套完全独立的 Runtime。平台保留一套稳定的状态、权限、预算、证据和审计基础设施；通过版本化 Method Registry 组合不同方法。

## 系列文章

| 顺序 | 文章 | 解决的问题 | 主要交付 |
|---|---|---|---|
| 00 | [总索引](./README.md) | 系列如何阅读和落地 | 路线与依赖 |
| 01 | [Method Registry 与 Skill Catalog](./01-method-registry-and-skill-catalog.md) | 系统有哪些可用方法？如何描述、组合、校验和版本化？ | MethodSpec、Capability、Skill Manifest |
| 02 | [Task Router：任务识别与方法选择](./02-task-router.md) | 给定研究问题，为什么选择某种方法？ | Router Pipeline、决策合同、TypeScript 示例 |
| 03 | [Recipe Compiler：从方法组合到 ResearchPlan](./03-recipe-compiler-and-plan-dsl.md) | 如何把方法组合编译成有依赖的 DAG？ | Plan DSL、编译校验、动态重规划 |
| 04 | [Runtime Executor：持久化执行与恢复](./04-runtime-executor-and-durable-state.md) | 如何执行、暂停、恢复、取消、重试和部分交付？ | State Machine、Run Event、Checkpoint、S3 / DuckDB 实现 |
| 05 | [金融研究 Recipe Library](./05-financial-research-recipe-library.md) | 不同金融研究任务到底如何执行？ | Earnings、Peer、Thesis、Valuation、Forecast、Event 等 Recipe |
| 06 | [Router Evals 与金融研究基准](./06-router-evals-and-benchmarking.md) | 如何证明路由和方法真的选对了？ | Gold Set、指标、实验和基准使用边界 |
| 07 | [Provider / Tool Adapter](./07-provider-and-tool-adapters.md) | 如何替换模型和托管式 Deep Research Runtime？ | Adapter Contract、能力协商和降级 |
| 08 | [TypeScript POC 纵向实现蓝图](./08-typescript-poc-implementation-blueprint.md) | 如何把各层落成可执行的 TypeScript 服务？ | 模块结构、Zod 合同、接口、Vertical Slice 和 DoD |

## 推荐阅读顺序

第一次了解设计：00 → 01 → 02 → 03 → 04。

落地金融 POC：01 → 02 → 03 → 04 → 05 → 06。

评估不同模型 / Agent Runtime：06 → 07，再回到 02 调整路由策略；准备开始编码：08。

## 系统边界

| 层 | 归属 | 不应承担的职责 |
|---|---|---|
| Research Request | 用户需求、研究范围、来源约束 | 决定内部执行细节 |
| Method Registry | 方法和工具能力的静态定义 | 运行时保存任务状态 |
| Task Router | 识别任务并推荐方法组合 | 绕过 ACL / License / Budget |
| Recipe Compiler | 将方法组合成可执行 Plan | 自行扩大用户授权 |
| Runtime Executor | 持久化运行、Checkpoint、重试和事件 | 决定研究结论真假 |
| Provider Adapter | 调用具体模型、Agent 或托管研究服务 | 定义金融研究业务语义 |
| Evidence / Metric Services | 原始证据、事实、计算轨迹 | 由模型自由写入未验证数值 |
| Evaluation | 量化质量、成本、延迟和路由表现 | 用单一总分掩盖错误类型 |

## POC 实施顺序

1. 先建立 Method Registry 和 8–12 个常用 Method，不先实现所有目录项。
2. 建立 Rule-based Pre-router，覆盖直接事实、财务计算、固定财报流程、Grid 和增量更新。
3. 只对开放式、混合式任务启用 LLM Task Planner。
4. Recipe Compiler 先支持 Sequential、Fan-out/Fan-in、Map-Reduce、Bounded DAG。
5. Executor 先实现 Run / Track State、Budget、Checkpoint、Idempotency、Partial Result。
6. 用路由测试集证明该方法选择优于“所有任务统一走 Agent Loop”。
7. 最后接入多 Agent 和托管式 Deep Research Provider。

## 设计资料

- [总体设计与基础 Options](../alpha-sense-like-deep-research-industry-best-practices.md)
- [方法选项与路由总目录](../alpha-sense-like-deep-research-method-options-and-routing.md)
- [OpenAI Responses Multi-agent](https://developers.openai.com/api/docs/guides/responses-multi-agent)
- [Anthropic Agent Workflow Patterns](https://claude.com/resources/articles/common-workflow-patterns-for-ai-agents-and-when-to-use-them)
- [LangGraph Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
- [FinanceHarness / FinanceGym](https://aclanthology.org/2026.findings-emnlp.2251/)

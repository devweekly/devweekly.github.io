---
title: "ADR-002：POC 阶段不自建 Runtime、Registry 服务和 Recipe Compiler"
date: 2026-12-26
status: Accepted
---

# ADR-002：POC 阶段不自建 Runtime、Registry 服务和 Recipe Compiler

## 状态

Accepted。范围仅限当前研究与轻量 POC 阶段。

## 背景

原始设计把 Method Registry、Task Router、Recipe Compiler、Runtime Executor 和 Router Evals 作为五个独立工程模块。这样的拆分适合讨论一个长期产品平台，但对当前目标过重：本阶段要验证架构、方法论和实际研究效果，不是实现一套全新的 Agent Infra。

## 决策

| 原概念 | POC 采用方式 |
|---|---|
| Method Registry | Markdown Method Catalog + Deep Agents Skills |
| Task Router | 最小确定性预路由 + Deep Agents Supervisor |
| Recipe Compiler | 版本化 Markdown Recipe + 可审阅任务清单 |
| Runtime Executor | Deep Agents Harness + LangGraph Runtime |
| Router Evals | LangSmith Trace / Dataset / Experiment + 金融研究 Rubric |
| Provider Adapter | 固定一个主要 Model Integration；工具优先通过 LangChain / MCP |
| Evidence Store | 原始来源、S3 工件、CSV / JSON / Markdown、DuckDB 结果 |

## 明确不建设

- 不实现通用 Registry 数据库与管理服务；
- 不实现通用 Recipe DSL、Parser、Type Checker 或 DAG Compiler；
- 不实现自建 Scheduler、Event Store、Checkpoint Service；
- 不实现完整 Provider Adapter Framework；
- 不实现分布式 Budget Controller；
- 不实现生产级 UI、身份、租户和多云部署。

## 保留的设计责任

不自建基础设施不代表取消业务控制。必须在研究设计和 POC 中明确：

- 用户范围、As-of、来源许可和只读访问；
- Skill 输入、输出、适用条件和完成标准；
- Supervisor 的选择理由、备选方案和失败降级；
- Research Plan 的步骤、依赖、停止条件和人工审阅点；
- Evidence / Claim / Metric Trace 的可复核结构；
- POC 的预算上限与同条件比较规则。

## 允许下沉到 LangGraph 的例外

只有当 POC 证据表明某项工作流需要严格的程序化顺序、复杂条件分支、可控并发或自定义恢复时，才单独评估显式 LangGraph Graph。不得先建设通用编译器或执行引擎，再寻找任务验证它。

## 重新评估条件

当至少两个实际 POC 场景反复暴露同一种 Deep Agents 能力缺口，且通过配置、Skill、Tool 或现有 Middleware 无法解决时，才提出新的基础设施设计。

## 参考

- [Deep Agents Overview](https://docs.langchain.com/oss/javascript/deepagents/overview)
- [LangGraph Checkpointers](https://docs.langchain.com/oss/javascript/langgraph/checkpointers)

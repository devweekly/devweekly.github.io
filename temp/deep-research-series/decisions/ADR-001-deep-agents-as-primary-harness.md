---
title: "ADR-001：采用 LangChain Deep Agents 作为主要 Agent Harness"
date: 2026-12-26
status: Accepted
---

# ADR-001：采用 LangChain Deep Agents 作为主要 Agent Harness

## 状态

Accepted。适用于当前金融 Deep Research 文章系列与轻量 POC；不等同于永久锁定生产技术栈。

## 背景

目标是验证复杂金融研究任务如何被分解、检索、分析、核验和汇总。当前阶段的核心产出是架构设计、方法论、文章和少量 POC，而不是构建完整的 Agent 平台。

若从底层开始自行实现 Agent Loop、Subagent、上下文管理、文件系统、Checkpoint、Interrupt 和任务调度，会把精力消耗在通用基础设施，而不是金融研究方法和证据质量上。

## 决策

1. 采用 LangChain Deep Agents SDK 作为主要 Agent Harness。
2. POC 优先参考 JavaScript / TypeScript SDK；只使用必要的模型、工具和配置，不建设完整业务代码。
3. 将 LangGraph 视为底层运行时，优先复用其 State、Checkpoint、Streaming、Interrupt 和恢复能力。
4. 使用 Deep Agents Skills 表达可复用的研究流程知识；使用 Subagents 承担相对独立的专业任务。
5. 使用 LangChain 模型与工具集成以及 MCP 接入数据能力。
6. 使用 LangSmith 观察 Trace 并运行小规模 Evaluation。
7. S3 / DuckDB 作为研究数据和确定性计算平面，不将它们设计成 Agent Runtime。

## 备选方案

- **自建 Agent Runtime**：拒绝作为当前 POC 路线，通用执行设施并非当前研究问题。
- **直接使用 LangGraph 从零组织所有 Agent**：暂不采用；只有 Deep Agents 的 Harness 抽象不适合某个具体步骤时才下沉到 LangGraph。
- **每个供应商使用独立 Agent 框架**：暂不采用；先固定一个主模型和统一 Harness，避免实验变量膨胀。
- **LangSmith Managed Agents**：保留为后续托管部署选择；当前先以 SDK 验证能力和数据边界。

## 影响

正向影响：
- 优先复用现有 Agent Harness 能力；
- Skills / Subagents / Tools / Middleware 有明确分工；
- 可专注验证金融研究方法、证据、计算和路由质量；
- 减少 POC 中自研基础设施。

约束和风险：
- Deep Agents 的抽象与版本演进需要持续跟踪；
- Harness 不会自动解决金融 Evidence、As-of、数据许可和计算正确性；
- Subagent 上下文隔离不等于数据权限隔离；
- 需要用 POC 评估框架默认行为是否符合任务要求。

## 重新评估条件

满足以下任一条件时重新评估：
- Deep Agents 无法满足明确的执行控制或恢复需求；
- 自定义 LangGraph Graph 可以显著简化关键研究工作流；
- 现有工具、后端或权限模型无法满足数据安全约束；
- 对比实验显示其他框架在同样任务和预算下具有稳定优势。

## 参考

- [Deep Agents Overview](https://docs.langchain.com/oss/javascript/deepagents/overview)
- [Deep Agents Customization](https://docs.langchain.com/oss/javascript/deepagents/customization)
- [LangChain Runtimes, Frameworks, and Harnesses](https://docs.langchain.com/oss/javascript/concepts/products)

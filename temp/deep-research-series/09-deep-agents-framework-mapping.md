---
title: "Deep Research 生产落地系列 09：Deep Agents 生产架构与职责边界"
date: 2026-12-26
description: "明确 Deep Agents、LangGraph、模型、业务数据和人工审批在金融研究系统中的职责边界。"
tags: [Deep Research, Deep Agents, LangChain, LangGraph, Production]
---

# Deep Agents 生产架构与职责边界

## 1. 为什么采用 Deep Agents

金融研究任务通常需要读取多份文件、调用外部工具、分阶段完成分析，并保留中间结果。LangChain Deep Agents 提供 Supervisor、Skills、Subagents、文件系统和上下文管理等能力，适合作为这类业务的 Agent Harness。

首期不从零开发 Agent Loop，不重复实现框架已经提供的任务组织和运行能力。

## 2. 各层分别负责什么

| 层 | 采用方案 | 主要责任 |
|---|---|---|
| Agent Harness | LangChain Deep Agents | Supervisor、Skills、Subagents、工具调用 |
| Agent Runtime | LangGraph | State、Checkpoint、Interrupt、恢复 |
| 模型接入 | LangChain Model Integrations | 模型调用和结构化输出 |
| 外部工具 | LangChain Tools / MCP | 搜索、文件读取、财务数据查询 |
| 原始资料 | S3 或受控文档存储 | 原文、版本、发布日期和许可 |
| 财务数据 | DuckDB / Parquet | 标准化指标和确定性计算 |
| 运行管理 | LangSmith | Trace、耗时、工具错误和成本 |
| 业务治理 | 企业身份、权限和审批流程 | 访问控制、报告签核和审计 |

## 3. Deep Agents 在业务流程中的位置

### Supervisor

负责理解任务、安排步骤、选择 Skills、决定是否委派 Subagents，并整合结果。它不应该自己决定数据访问权限，也不负责审批正式报告。

### Skills

保存反复使用的业务方法。例如财报资料检索、指标核验和结论审查。Skills 按需加载，便于团队维护和持续改进。

### Subagents

承担边界清楚、可独立验收的任务。例如分别收集多家公司披露或进行独立反方审查。简单问题不应使用多个 Agent。

### Tools / MCP

真正访问 SEC、公司 IR、文件存储和财务数据库。工具必须由服务端执行权限与 As-of 检查。

### LangGraph

提供底层状态与恢复能力。业务应用仍需单独保存原始资料、财务数据、Evidence 和最终报告。

## 4. 当前五项设计如何落地

| 原先规划的模块 | 当前生产做法 |
|---|---|
| Method Registry | Markdown 业务方法目录 + Deep Agents Skills |
| Task Router | 确定性预检查 + Deep Agents Supervisor |
| Recipe Compiler | 可审阅的 Markdown Recipe |
| Runtime Executor | Deep Agents + LangGraph |
| Router Evals | LangSmith 运行追踪 + 业务质量验收指标 |

保留的是职责和业务规则，不是为每一项都建立独立微服务。

## 5. 生产架构图

[打开八张图的图册](./diagrams/README.md)

- **业务交付流程**：从用户需求到报告交付的岗位分工 — [HTML](./diagrams/business-delivery-flow.html) · [SVG](./diagrams/business-delivery-flow.svg)
- **Deep Agents 分工**：Supervisor、Skills、Subagents、Tools 和运行服务 — [HTML](./diagrams/deep-agents-team.html) · [SVG](./diagrams/deep-agents-team.svg)
- **资料与证据链**：原始来源、文件归档、财务计算和报告引用 — [HTML](./diagrams/evidence-data-chain.html) · [SVG](./diagrams/evidence-data-chain.svg)
- **生产质量门禁**：权限、As-of、数字、引用和人工审批 — [HTML](./diagrams/production-quality-gates.html) · [SVG](./diagrams/production-quality-gates.svg)
- **部署与安全边界**：企业入口、Agent 服务、数据区和外部服务 — [HTML](./diagrams/deployment-security-boundaries.html) · [SVG](./diagrams/deployment-security-boundaries.svg)
- **任务生命周期**：任务状态、人工介入、部分交付与失败恢复 — [HTML](./diagrams/task-lifecycle.html) · [SVG](./diagrams/task-lifecycle.svg)
- **人工审核闭环**：报告核对、退回修改、版本保存与发布 — [HTML](./diagrams/human-review-loop.html) · [SVG](./diagrams/human-review-loop.svg)
- **业务上线路线**：从单一流程到团队使用及规模扩展 — [HTML](./diagrams/business-rollout-roadmap.html) · [SVG](./diagrams/business-rollout-roadmap.svg)

## 6. 不应交给 Agent 自己决定的事情

- 用户和团队能访问哪些数据；
- 某个来源是否符合授权和许可；
- 历史 As-of 查询应排除哪些资料；
- 财务数字和公式是否正确；
- 正式报告能否对外发布；
- 是否可以执行交易、发邮件或修改外部系统。

这些控制必须由身份系统、数据服务、确定性计算工具和人工审批执行。

## 7. 何时才需要定制开发

只有当实际业务出现明确缺口时才定制：
- 现有工具无法执行企业权限规则；
- 有固定的审批和流程顺序无法由配置满足；
- 需要复杂并发、恢复或任务取消；
- 需要与现有数据仓库或文档系统集成；
- 运营指标显示当前方案无法达到时效或成本要求。

优先通过现成工具、配置、Skill 和 LangGraph 工作流解决。不要仅为了架构看起来完整而增加服务。

---
title: "金融 Deep Research 业务落地手册"
date: 2026-12-26
description: "以 LangChain Deep Agents 为基础，定义业务场景、研究方法、Agent 分工、数据证据、运行控制和上线验收。"
tags: [Deep Research, Deep Agents, Finance, Production, Business]
---

# 金融 Deep Research 业务落地手册

本手册面向实际投研、财务分析和企业研究业务。目标是把用户问题转成**有来源、有计算依据、可审阅、可交付的业务报告**，并逐步进入团队日常工作流。

总体架构见：[金融 Research Workbench：Snowflake + Deep Agents 生产架构](../../alpha-sense-like-financial-insights-production-architecture.md)。

POC 的两项必选技术是 **Snowflake 数据源**和 **LangChain Deep Agents Runtime**。Deep Agents 底层使用的 LangGraph 不单独选型；LangSmith、S3、DuckDB、Parquet、MCP 和其他独立服务均为可选。

## 业务架构图

[打开十张图的图册](../diagrams/README.md)

- **业务交付流程**：从用户需求到报告交付的岗位分工 — [HTML](../diagrams/business-delivery-flow.html) · [SVG](../diagrams/business-delivery-flow.svg)
- **Deep Agents 分工**：Supervisor、Skills、Subagents、Tools 和运行服务 — [HTML](../diagrams/deep-agents-team.html) · [SVG](../diagrams/deep-agents-team.svg)
- **资料与证据链**：原始来源、文件归档、财务计算和报告引用 — [HTML](../diagrams/evidence-data-chain.html) · [SVG](../diagrams/evidence-data-chain.svg)
- **生产质量门禁**：权限、As-of、数字、引用和人工审批 — [HTML](../diagrams/production-quality-gates.html) · [SVG](../diagrams/production-quality-gates.svg)
- **部署与安全边界**：企业入口、Agent 服务、数据区和外部服务 — [HTML](../diagrams/deployment-security-boundaries.html) · [SVG](../diagrams/deployment-security-boundaries.svg)
- **任务生命周期**：任务状态、人工介入、部分交付与失败恢复 — [HTML](../diagrams/task-lifecycle.html) · [SVG](../diagrams/task-lifecycle.svg)
- **人工审核闭环**：报告核对、退回修改、版本保存与发布 — [HTML](../diagrams/human-review-loop.html) · [SVG](../diagrams/human-review-loop.svg)
- **业务上线路线**：从单一流程到团队使用及规模扩展 — [HTML](../diagrams/business-rollout-roadmap.html) · [SVG](../diagrams/business-rollout-roadmap.svg)
- **Deep Research 工作流**：开放式研究任务的动态检索、计算、审查和交付 — [HTML](../diagrams/deep-research-workflow.html) · [SVG](../diagrams/deep-research-workflow.svg)
- **Generative Grid 批量处理**：固定文档 × 问题矩阵、缓存和单元格重跑 — [HTML](../diagrams/generative-grid-pipeline.html) · [SVG](../diagrams/generative-grid-pipeline.svg)

## 工作流选型

[Deep Research 与 Generative Grid：两类金融研究业务的生产架构](../../alpha-sense-like-deep-research-and-generative-grid-production-design.md) 说明开放式研究和固定文档矩阵的区别。两者共用来源、财务数据、权限和证据服务，但不使用同一种执行方式。

## 业务材料

| 内容 | 用途 |
|---|---|
| [业务场景与目标](./business-case.md) | 明确第一条实际业务流程和交付物 |
| [研究方法目录](./method-catalog.md) | 明确每种业务问题该用什么方法 |
| [任务分派规则](./routing-policy.md) | Supervisor 何时顺序执行、何时委派 |
| [运行控制与岗位职责](./operations.md) | 权限、来源、预算、人工审批和日常运营 |
| [质量验收标准](./acceptance.md) | 报告质量、准确率、可追溯性和业务价值 |
| [上线计划](./rollout-plan.md) | 从内部试用到正式业务使用的阶段 |
| [来源登记表](./source-register.md) | 原始来源、发布时间和使用约束 |
| [Q3 来源与字段摄取映射](./ingestion-mapping-q3-2025.md) | S1–S6 到 Source Location、Financial Fact 和 Metric Trace 的字段映射 |
| [机器可读映射样例](./fixtures/q3-2025-source-fact-map.json) | 可供 Snowflake 字段映射与摄取开发使用的 JSON 种子样例，尚未入库 |
| [财务数据参考表](./financial-data-baseline.md) | Q3 部分数值已人工核验；Q1 / Q2 和正式数据入库仍待完成 |
| [数据与证据契约](./data-contracts.md) | 定义 Source、Fact、Metric Trace、Evidence、Claim 和 Run 的字段及关系 |
| [As-of 与期间语义](./as-of-and-period-rules.md) | 规定公开时间、重述、财年、YTD 和历史数据过滤 |
| [金融指标字典](./metric-dictionary.md) | 统一指标定义、公司 KPI 和同行可比边界 |
| [报告验证用例](./report-validation-cases.md) | 可重复执行的确定性数据检查和两类真实报告验收 |
| [研究报告模板](./report-template.md) | 统一摘要、指标、Claim、Evidence、限制和审批记录 |
| [研究任务说明与一页决策简报模板](./research-brief-and-decision-memo-template.md) | 检索前明确决策问题，交付时突出相对基准的判断变化 |
| [历史任务盲评](./historical-blind-review.md) | 用固定 As-of 的历史任务比较系统与分析师输出 |
| [首批真实报告与判断简报样例](./reports/README.md) | ER-01、PC-01 以及 DB-01 一页研究判断示例 |
| [运行记录](./run-records/README.md) | 区分人工来源核验与正式应用链运行 |
| [运行记录模板](./run-record-template.md) | 记录每次业务任务的数据快照、成本、耗时和问题 |

## POC 契约测试与集成路径

[Financial Data Query POC](../poc/README.md)：包含查询输入 Schema 和 Node.js 内置测试。当前仅为合成数据规则验证，尚未完成真实 Snowflake 接入和 Deep Agents 端到端运行。

## 架构决策

- [ADR-001：采用 LangChain Deep Agents 作为必选 Agent Runtime](../decisions/ADR-001-deep-agents-as-primary-harness.md)
- [ADR-002：优先复用 Deep Agents，不重复建设通用执行平台](../decisions/ADR-002-no-custom-runtime-or-compiler.md)
- [ADR-003：Snowflake 数据源与 Deep Agents Runtime 是 POC 的两项必选技术](../decisions/ADR-003-required-snowflake-and-deep-agents.md)

## Deep Agents 可直接使用的业务材料

- [三个业务 Skills](./skills/README.md)
- [Supervisor 指令](./prompts/supervisor.md)
- [专业 Agent 职责](./prompts/subagent-roles.md)
- [Earnings Review 流程](./recipes/earnings-review.md)
- [Peer Comparison 流程](./recipes/peer-comparison.md)

## 首期业务场景

对比 Microsoft、Amazon、Alphabet 的云业务、AI 基础设施投入和利润变化。使用固定历史截止日期，是为了让每次运行都能还原当时已公开的信息；进入正式业务后，截止日期改为用户选择的 As-of Date。

交付不是“回答一段话”，而是：

1. 管理层可以直接阅读的结论摘要；
2. 公司与期间可比的财务指标；
3. 重要经营表述的变化；
4. 关键结论的原始来源；
5. 反向证据、口径差异和待核实事项；
6. 后续需要跟踪的经营信号。

## 设计原则

- **先保证数字与来源，再追求分析深度。**
- 能由 SQL、财务规则或确定性工具计算的，不让模型猜。
- Skills 负责稳定的方法和检查步骤；Deep Agents 内的 Snowflake Tool 负责必需的数据查询；MCP 和外部来源读取工具按需选用。
- Subagents 只负责边界清楚、结果可独立验收的工作。
- 简单问题直接完成，不为了使用多 Agent 而增加复杂度。
- 数据权限、来源许可、As-of 和写操作控制必须在工具或服务端执行。
- 报告输出保留事实、计算、管理层表述和分析判断的区别。

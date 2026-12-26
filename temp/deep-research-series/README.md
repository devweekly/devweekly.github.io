---
title: "金融 Deep Research 生产落地系列"
date: 2026-12-26
description: "以 LangChain Deep Agents 为核心，将金融研究能力建设成可在投研和企业分析团队实际使用的业务流程。"
tags: [AI, Deep Research, Deep Agents, Finance, Production, Architecture]
---

# 金融 Deep Research 生产落地系列

本系列面向实际业务使用：让投研、财务和战略团队更快完成披露资料收集、财务指标核对、同行对比、经营变化分析和报告交付。

**POC 只有两个必选技术：Snowflake 数据源 + LangChain Deep Agents Runtime。** 其他技术组件均为可选，不预先要求 S3、DuckDB、Parquet、MCP、LangSmith 或独立 LangGraph 编排。用 Skills 维护专业方法，Supervisor 选择执行步骤，Tools 通过最薄的 Snowflake 连接读取数据，业务负责人保留重要结论的审核权。

## 总体生产架构

[金融 Research Workbench：Snowflake + Deep Agents 生产架构](../alpha-sense-like-financial-insights-production-architecture.md)

本文档说明整体产品范围、技术分层、数据架构、Agent 工作流、权限控制和分阶段上线；本系列继续展开各项业务流程。

## 生产架构图

[打开十张图的图册](./diagrams/README.md)

- **业务交付流程**：从用户需求到报告交付的岗位分工 — [HTML](./diagrams/business-delivery-flow.html) · [SVG](./diagrams/business-delivery-flow.svg)
- **Deep Agents 分工**：Supervisor、Skills、Subagents、Tools 和运行服务 — [HTML](./diagrams/deep-agents-team.html) · [SVG](./diagrams/deep-agents-team.svg)
- **资料与证据链**：原始来源、文件归档、财务计算和报告引用 — [HTML](./diagrams/evidence-data-chain.html) · [SVG](./diagrams/evidence-data-chain.svg)
- **生产质量门禁**：权限、As-of、数字、引用和人工审批 — [HTML](./diagrams/production-quality-gates.html) · [SVG](./diagrams/production-quality-gates.svg)
- **部署与安全边界**：企业入口、Agent 服务、数据区和外部服务 — [HTML](./diagrams/deployment-security-boundaries.html) · [SVG](./diagrams/deployment-security-boundaries.svg)
- **任务生命周期**：任务状态、人工介入、部分交付与失败恢复 — [HTML](./diagrams/task-lifecycle.html) · [SVG](./diagrams/task-lifecycle.svg)
- **人工审核闭环**：报告核对、退回修改、版本保存与发布 — [HTML](./diagrams/human-review-loop.html) · [SVG](./diagrams/human-review-loop.svg)
- **业务上线路线**：从单一流程到团队使用及规模扩展 — [HTML](./diagrams/business-rollout-roadmap.html) · [SVG](./diagrams/business-rollout-roadmap.svg)
- **Deep Research 工作流**：开放式研究任务的动态检索、计算、审查和交付 — [HTML](./diagrams/deep-research-workflow.html) · [SVG](./diagrams/deep-research-workflow.svg)
- **Generative Grid 批量处理**：固定文档 × 问题矩阵、缓存和单元格重跑 — [HTML](./diagrams/generative-grid-pipeline.html) · [SVG](./diagrams/generative-grid-pipeline.svg)

## 两类研究工作流

- [Deep Research 与 Generative Grid：两类金融研究业务的生产架构](../alpha-sense-like-deep-research-and-generative-grid-production-design.md)

该文档说明开放式研究与固定文档矩阵的业务区别、执行方式、缓存和运行指标。

## 业务落地手册

[打开完整业务落地手册](./production-playbook/README.md)

重点内容：
- [首期业务场景](./production-playbook/business-case.md)
- [研究方法目录](./production-playbook/method-catalog.md)
- [任务分派规则](./production-playbook/routing-policy.md)
- [生产运行与岗位职责](./production-playbook/operations.md)
- [质量验收与运营指标](./production-playbook/acceptance.md)
- [从内部试用到正式上线](./production-playbook/rollout-plan.md)
- [官方来源登记表](./production-playbook/source-register.md)
- [财务数据参考表（Q3 部分已核验，Q1 / Q2 待核验）](./production-playbook/financial-data-baseline.md)
- [金融研究数据与证据契约](./production-playbook/data-contracts.md)
- [As-of 与财务期间语义](./production-playbook/as-of-and-period-rules.md)
- [金融指标字典与同行可比规则](./production-playbook/metric-dictionary.md)
- [报告验证用例](./production-playbook/report-validation-cases.md)
- [研究报告模板](./production-playbook/report-template.md)
- [首批真实研究报告 ER-01 / PC-01](./production-playbook/reports/README.md)
- [首批报告运行记录](./production-playbook/run-records/README.md)

## 系列文章

| 顺序 | 文章 | 业务问题 |
|---|---|---|
| 01 | [研究方法与 Skills](./01-method-registry-and-skill-catalog.md) | 如何维护可复用的研究方法，而不是堆长 Prompt？ |
| 02 | [任务分派与 Supervisor](./02-task-router.md) | 什么时候直接完成，什么时候委派专业 Agent？ |
| 03 | [把研究步骤写成可重复的 Recipe](./03-recipe-compiler-and-plan-dsl.md) | 每一步留下什么结果，遇到什么情况要停下来？ |
| 04 | [运行状态、断点恢复与资料归档](./04-runtime-executor-and-durable-state.md) | 失败后怎样恢复，怎样避免覆盖旧资料？ |
| 05 | [金融研究任务目录与优先顺序](./05-financial-research-recipe-library.md) | 哪些流程现在有操作说明，哪些只是候选？ |
| 06 | [怎样衡量一份研究报告是否真的有用](./06-production-quality-and-operations.md) | 怎样测量准确性、人工时间和总成本？ |
| 07 | [模型、数据源和工具怎样接入](./07-provider-and-tool-adapters.md) | 工具要返回什么字段，权限和失败如何处理？ |
| 08 | [从首份报告到团队使用](./08-financial-research-production-playbook.md) | 每个阶段要交付什么，达到什么条件才能继续？ |
| 09 | [Deep Agents 与业务系统的职责边界](./09-deep-agents-framework-mapping.md) | 哪些事情框架能做，哪些必须由业务系统保证？ |
| 10 | [对标 AlphaSense：从证据正确到判断增量](./10-alphasense-benchmark-gap-audit.md) | 怎样让研究报告提供相对基准的判断增量？ |

## 判断质量与盲评

- [研究任务说明与一页决策简报模板](./production-playbook/research-brief-and-decision-memo-template.md)
- [历史任务盲评方案](./production-playbook/historical-blind-review.md)
- [统一机器可读数据契约](./poc/data-contract.schema.json)

## POC 契约测试与集成路径

[Financial Data Query POC](./poc/README.md)：验证参数化查询、As-of 过滤、ACL 边界和基本财务期间规则。当前使用合成夹具，尚未连接真实 Snowflake，也尚未启动 Deep Agents；它只验证查询契约和确定性规则。

## 实施进度

[生产落地 Checklist](./IMPLEMENTATION-CHECKLIST.md) 是唯一进度入口。当前已整理总体生产架构、业务方法、Skills、Recipes、岗位职责、业务验收标准和十张架构图；剩余工作集中在真实数据接入、实际业务任务运行、成本与质量记录、团队验收和正式上线门禁。

## 架构决策

- [ADR-001：LangChain Deep Agents 是必选 Agent Runtime](./decisions/ADR-001-deep-agents-as-primary-harness.md)
- [ADR-002：优先复用 Deep Agents，不重复建设通用执行平台](./decisions/ADR-002-no-custom-runtime-or-compiler.md)
- [ADR-003：Snowflake 数据源与 Deep Agents Runtime 是 POC 的两项必选技术](./decisions/ADR-003-required-snowflake-and-deep-agents.md)

## 审核与分析

- [系列审核报告（2026-12-26）：文档 / POC / 架构的一致性与可执行性](./REVIEW-2026-12-26.md)
- [对标 AlphaSense：从证据正确到判断增量](./10-alphasense-benchmark-gap-audit.md)

## 业务实施原则

1. 先解决一个真实且高频的业务问题，再扩大任务范围。
2. 数字、期间、口径和来源准确是第一优先级。
3. 确定性数据从 Snowflake 读取，计算交给 Snowflake SQL 或确定性代码，不让模型猜数字。
4. Skills 维护稳定的业务步骤；Deep Agents 内的 Snowflake Tool 执行必需数据查询；MCP 仅为可选传输方式。
5. 只有真正独立的工作才委派 Subagents。
6. 报告必须允许业务人员核对、修改和审批。
7. 上线价值以节省时间、减少返工、提高来源覆盖和降低单份报告成本衡量。

## 旧资料说明

历史方案和旧实现目录不再作为当前实施入口。相关业务方法、Skills、Recipes 和运行要求已整理到生产业务手册；旧路径只保留必要的链接兼容说明。

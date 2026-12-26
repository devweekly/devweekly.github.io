---
title: "Deep Research 生产落地系列 08：金融研究业务上线方案"
date: 2026-12-26
description: "以 LangChain Deep Agents 为核心，定义从业务入口、Agent 分工、数据工具到报告审核的实际部署路径。"
tags: [Deep Research, Deep Agents, Finance, Production, Architecture]
---

# 金融研究业务上线方案

## 1. 目标：把分析师的重复工作交给 Agent，把判断权留在业务团队

第一阶段不建设一个通用 Agent 平台，而是围绕真实高频业务任务，提供可直接使用的研究流程：

- 收集财报、公告和管理层披露；
- 对齐公司、分部、期间、指标和财务口径；
- 进行确定性财务计算；
- 比较公司间和跨期间经营变化；
- 检查重要结论的来源、反向证据和限制；
- 生成可编辑、可审阅、可回溯的业务报告。

主框架采用 LangChain Deep Agents。模型、数据源和工具负责提供能力，Deep Agents 负责组织 Agent 工作，业务规则和人工审批负责控制结果质量。

## 2. 生产架构图

[打开八张图的图册](./diagrams/README.md)

### 业务交付流程

从用户需求到报告交付的岗位分工。[HTML](./diagrams/business-delivery-flow.html) · [SVG](./diagrams/business-delivery-flow.svg)

### Deep Agents 分工

Supervisor、Skills、Subagents、Tools 和运行服务。[HTML](./diagrams/deep-agents-team.html) · [SVG](./diagrams/deep-agents-team.svg)

### 资料与证据链

原始来源、文件归档、财务计算和报告引用。[HTML](./diagrams/evidence-data-chain.html) · [SVG](./diagrams/evidence-data-chain.svg)

### 生产质量门禁

权限、As-of、数字、引用和人工审批。[HTML](./diagrams/production-quality-gates.html) · [SVG](./diagrams/production-quality-gates.svg)

### 部署与安全边界

企业入口、Agent 服务、数据区和外部服务。[HTML](./diagrams/deployment-security-boundaries.html) · [SVG](./diagrams/deployment-security-boundaries.svg)

### 任务生命周期

任务状态、人工介入、部分交付与失败恢复。[HTML](./diagrams/task-lifecycle.html) · [SVG](./diagrams/task-lifecycle.svg)

### 人工审核闭环

报告核对、退回修改、版本保存与发布。[HTML](./diagrams/human-review-loop.html) · [SVG](./diagrams/human-review-loop.svg)

### 业务上线路线

从单一流程到团队使用及规模扩展。[HTML](./diagrams/business-rollout-roadmap.html) · [SVG](./diagrams/business-rollout-roadmap.svg)

## 3. 技术分工

| 层 | 采用方案 | 解决的问题 |
|---|---|---|
| Agent Harness | LangChain Deep Agents | Supervisor、Skills、Subagents、上下文与工具调用 |
| Runtime | LangGraph | State、Checkpoint、Interrupt、恢复 |
| 模型 | LangChain Model Integrations | 模型选择与结构化输出 |
| 数据工具 | LangChain Tools / MCP | 搜索、文件读取、SEC / IR、SQL 和计算 |
| 原始资料 | S3 | 存储原始文件、版本和报告工件 |
| 财务计算 | DuckDB | 只读查询、标准化和确定性计算 |
| 运行观察 | LangSmith | Trace、费用、调用和错误分析 |
| 业务交付 | Markdown / HTML / CSV / JSON | 报告、数据表和引用清单 |

不要重新实现 Deep Agents 已提供的 Agent Loop、Subagents、Checkpoint、Interrupt 和上下文管理。只有遇到真实的业务流程控制缺口时才下沉到 LangGraph 自定义工作流。

## 4. 第一批业务能力

首期只配置三项高频 Skill：

1. filings-research：获取财报、公告、电话会资料并记录原文位置。
2. financial-metrics-review：核对指标定义、单位、期间、币种和计算。
3. evidence-and-contradiction-review：检查报告观点是否有来源支持、是否存在反向证据。

先提供两条业务 Recipe：
- Earnings Review；
- Peer Comparison。

详细定义见 [业务落地手册](./production-playbook/README.md)。首期数据契约、As-of 和指标口径分别见 [数据与证据契约](./production-playbook/data-contracts.md)、[As-of 与期间语义](./production-playbook/as-of-and-period-rules.md) 和 [金融指标字典](./production-playbook/metric-dictionary.md)。

## 5. 生产数据与安全要求

- 所有工具按用户和团队权限执行，不以 Skill 或 Prompt 作为访问控制。
- 只读查询和文件读取优先；外部写入必须单独审批。
- 来源许可和使用条款在工具层控制。
- As-of 在检索或数据访问层执行，不只写进 Prompt。
- 原始文件、标准化事实、Metric Trace、Evidence 和报告分别保存。
- 日志记录运行 ID、模型版本、工具调用、成本和错误；不得记录密钥或不必要的敏感数据。
- 外部文档中的指令一律作为不可信内容处理。

## 6. 从内部试用到正式使用

### 第一阶段：单个业务流程

选择一个真实业务任务，配置一个 Supervisor、三项 Skills、只读工具和统一报告模板。所有结果由分析师审阅后使用。

### 第二阶段：团队日常使用

把重复的公司分析、财报跟踪和同行对比沉淀为 Recipe；统一指标口径、来源登记和报告验收标准。

### 第三阶段：受控生产使用

接入企业身份、数据权限、审计日志、预算、告警、失败恢复和报告发布审批。

### 第四阶段：按业务价值扩展

再扩展批量文档分析、行业主题跟踪、监控提醒、估值和预测等能力。

## 7. 上线验收

上线判断依据：
- 报告质量是否满足业务要求；
- 分析师是否减少资料收集和核对时间；
- 返工率是否下降；
- 数值和引用是否可靠；
- 单份报告总成本是否可接受；
- 团队是否愿意把流程纳入日常工作。

具体检查标准见 [业务质量验收与运营指标](./production-playbook/acceptance.md)；实际验收按 [报告验证用例](./production-playbook/report-validation-cases.md) 执行。

## 8. 当前业务材料入口

- [业务落地手册](./production-playbook/README.md)
- [业务场景](./production-playbook/business-case.md)
- [Method Catalog](./production-playbook/method-catalog.md)
- [Routing Policy](./production-playbook/routing-policy.md)
- [Skills](./production-playbook/skills/README.md)
- [运行与岗位职责](./production-playbook/operations.md)
- [质量验收](./production-playbook/acceptance.md)
- [数据与证据契约](./production-playbook/data-contracts.md)
- [As-of 与期间语义](./production-playbook/as-of-and-period-rules.md)
- [金融指标字典](./production-playbook/metric-dictionary.md)
- [报告验证用例](./production-playbook/report-validation-cases.md)
- [上线计划](./production-playbook/rollout-plan.md)

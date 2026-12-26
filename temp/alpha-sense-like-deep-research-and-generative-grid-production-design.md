---
title: "Deep Research 与 Generative Grid：两类金融研究业务的生产架构"
date: 2026-12-26
description: "将开放式研究与固定文档矩阵分开设计，共用来源、财务数据、权限和证据服务。"
tags: [Finance, Deep Research, Generative Grid, Deep Agents, Production, Architecture]
---

# Deep Research 与 Generative Grid：两类金融研究业务的生产架构

金融研究工作台里有两种经常被混在一起的工作：一种是围绕开放问题逐步寻找资料、核对数字和形成判断；另一种是对一组固定文档反复回答一组固定问题，生成可比较的矩阵。

两者共用公司主体、来源、指标定义、权限、证据和报告服务，但执行方式应当不同。**不要把批量单元格任务做成数百个长流程 Agent，也不要把开放式研究压成固定问答表。**

## 1. 两类业务任务的区别

| 维度 | Deep Research | Generative Grid |
|---|---|---|
| 用户输入 | 一个开放问题、公司 / 主题范围和时间 | 一组文档、一组问题和输出字段 |
| 工作路径 | 依据证据缺口动态调整 | 任务矩阵在开始时基本确定 |
| 典型任务 | 分析云业务增长和 AI 投入变化的原因 | 对 30 家公司 × 12 个问题抽取同一组经营信息 |
| 核心执行 | Deep Agents Supervisor + Skills + 必要的 Subagents | Job Manager + 文档处理 + 批量模型调用 + 缓存 |
| 数据处理 | 多轮检索、确定性计算、反向证据 | 单元格级抽取、结构化结果、字段校验 |
| 失败处理 | 缩小结论、补充来源或交给人工 | 只重跑失败或过期的单元格 |
| 主要交付 | 可读的研究报告和证据链 | 可筛选、可导出、可审核的结果矩阵 |
| 主要运营指标 | 交付时间、数字和引用准确率、人工返工 | 单元格完成率、字段有效率、缓存命中、重跑量、单位成本 |

## 2. 两类流程共用的服务

两类功能应共用这些基础能力：

- **Company / Entity**：公司主体、别名、Ticker、CIK、业务分部。
- **Source Service**：SEC、公司 IR、授权来源、文件版本和发布日期。
- **Document Service**：PDF、HTML、XBRL、表格解析和原文位置。
- **Financial Data Service**：指标定义、Fact、期间、单位、币种和确定性计算。
- **Evidence Service**：原始出处、页码 / 章节 / 表格、引用位置和版本。
- **Access Policy**：企业身份、团队权限、数据许可、As-of 和只读控制。
- **Report / Grid Artifacts**：报告、结果矩阵、审核记录和版本。
- **Observability**：调用、成本、耗时、失败和人工修改记录。

这些能力是业务共享的，不需要为 Deep Research 和 Grid 各自维护两套数据和权限服务。两类流程共用同一套 [数据与证据契约](./deep-research-series/production-playbook/data-contracts.md)、[As-of 与期间语义](./deep-research-series/production-playbook/as-of-and-period-rules.md) 和 [金融指标字典](./deep-research-series/production-playbook/metric-dictionary.md)，避免同一来源、Fact 或 Claim 在两种流程中出现不同定义。

## 3. Deep Research：开放式研究工作流

[Deep Research 工作流图](./deep-research-series/diagrams/deep-research-workflow.html) · [SVG](./deep-research-series/diagrams/deep-research-workflow.svg)

### 3.1 典型流程

1. 用户提交研究问题、公司 / 行业范围、期间和 As-of。
2. 入口检查主体、来源权限、工具和预算。
3. Deep Agents Supervisor 选择 Earnings / Peer / Theme 等 Recipe 和必要 Skills。
4. Filings Researcher 检索 SEC、公司 IR 和其他批准来源。
5. Financial Data Analyst 使用 DuckDB 进行确定性查询和复算。
6. Evidence / Claim 服务保存重要原文、指标和计算关联。
7. Skeptical Reviewer 检查反向证据、指标口径和过度推断。
8. 分析师审阅结论并完成报告交付。

### 3.2 Agent 分工

Supervisor 是任务负责人，不需要把每一个步骤都转成 Subagent。只有当任务能够独立处理、有清楚的输入输出并且能独立验收时，才进行委派。

适合委派：
- 按公司并行收集季度披露；
- 按主题独立整理不同来源；
- 独立查找可能推翻关键结论的资料。

不适合委派：
- 单个财务指标查询；
- 简单计算；
- 必须共享同一上下文且不能独立验收的步骤；
- 需要修改同一份共享文件的任务。

### 3.3 Deep Agents 的责任边界

- Skills 保存团队认可的研究方法；
- Tools / MCP 负责读取真实数据和执行查询；
- DuckDB 负责数值计算；
- LangGraph 提供底层状态、Checkpoint 和恢复；
- LangSmith 观察运行过程；
- 企业数据服务负责权限、许可和 As-of；
- 业务负责人确认重要判断和正式发布。

## 4. Generative Grid：固定问题矩阵批量处理

[Generative Grid 批量处理图](./deep-research-series/diagrams/generative-grid-pipeline.html) · [SVG](./deep-research-series/diagrams/generative-grid-pipeline.svg)

### 4.1 适用任务

Grid 适用于一组固定文档和一组固定问题，例如：

- 对多个发行人统一抽取产品、地区、业务分部和客户类型；
- 对一批财报统一抽取管理层对需求、产能和资本开支的说明；
- 对多家公司按固定字段整理 RPO、Backlog、订单和业务增长口径；
- 对一组监管文件统一提取事件日期、主体、义务和状态。

如果用户的问题是开放式的、需要根据新证据不断改变研究方向，应该使用 Deep Research，而不是先把它拆成大量固定问题。

### 4.2 批量流程

1. 用户选择文档集合、问题模板和输出字段。
2. 系统冻结文档版本、问题版本和可用来源范围。
3. Job Manager 生成文档 × 问题的单元格任务。
4. Document Service 提供对应段落、表格或页面内容。
5. Batch Worker 通过批准的模型和固定结构输出结果。
6. Result Cache 保存单元格结果和版本信息。
7. Quality Gate 检查 Schema、必填字段、来源定位和异常值。
8. 用户查看 Grid，筛选缺失、冲突和低可信结果。
9. 只对失败、过期或人工退回的单元格重新处理。

### 4.3 单元格任务应具备的字段

每个 Grid Cell 至少记录：

- document_id 和文档版本；
- question_id 和问题版本；
- issuer / entity；
- 所需来源和 As-of；
- 输出 Schema 版本；
- model / prompt / extraction 版本；
- 结构化结果；
- Evidence ID 和原文定位；
- 状态、错误原因、费用和处理时间；
- 人工审核状态。

缓存键需要包含文档版本、问题版本、模型或提示词版本和所用 Schema。上游版本变化只刷新受影响的单元格，不应无条件重跑整张 Grid。

### 4.4 不要为每个单元格启动一个长流程 Agent

Grid 的任务单元通常结构相同、输入和输出可预测，适合批处理、受控并发、结果缓存和单元格级重试。

Deep Agents 可用于：
- 协助用户定义问题模板；
- 解释异常结果和字段分布；
- 处理无法由固定抽取流程解决的复杂单元格；
- 对整个 Grid 生成摘要和问题清单。

批量单元格本身应优先使用明确的处理步骤和结构化输出，不应默认每格启动一个拥有独立计划和工具循环的 Agent。

## 5. 质量和业务验收分别看什么

### Deep Research

- 报告是否回答了用户要求；
- 关键数字是否可复算；
- 重要结论是否回到原始来源；
- 是否处理了反向证据和口径差异；
- 分析师修改时间和报告返工率；
- 单份报告总成本和交付时长。

### Generative Grid

- 必需单元格完成率；
- 结构化字段有效率；
- 来源定位有效率；
- 人工抽样错误率；
- 单元格缓存命中率；
- 失败和重跑率；
- 每千个单元格的总成本；
- 从文档变更到 Grid 更新的时间。

两个功能都必须把数据许可、访问权限和 As-of 放在服务端执行。模型输出必须保留来源定位；不能只显示一个没有出处的答案。

## 6. 生产推进顺序

1. 先完成共用的来源、主体、财务数据和 Evidence 服务。
2. 先上线 Earnings Review，验证 Deep Research 工作流和业务验收。
3. 再上线 Peer Comparison，复用财务指标和来源能力。
4. 选择字段固定、重复频率高的任务做首张 Generative Grid。
5. 将异常单元格、人工修正和文档版本变化纳入日常运营。
6. 根据使用频率、时间节省和错误率扩展更多 Grid 模板和研究 Recipe。

## 7. 相关材料

- [金融 Research Workbench 生产架构](./alpha-sense-like-financial-insights-production-architecture.md)
- [金融 Deep Research 生产落地系列](./deep-research-series/README.md)
- [生产业务手册](./deep-research-series/production-playbook/README.md)
- [业务质量验收标准](./deep-research-series/production-playbook/acceptance.md)
- [数据与证据契约](./deep-research-series/production-playbook/data-contracts.md)
- [As-of 与期间语义](./deep-research-series/production-playbook/as-of-and-period-rules.md)
- [金融指标字典](./deep-research-series/production-playbook/metric-dictionary.md)
- [报告验证用例](./deep-research-series/production-playbook/report-validation-cases.md)
- [生产架构图册](./deep-research-series/diagrams/README.md)

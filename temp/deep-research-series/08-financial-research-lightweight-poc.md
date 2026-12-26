---
title: "Deep Research 方法与 POC 系列 08：金融研究轻量 POC 方案"
date: 2026-12-26
description: "使用 LangChain Deep Agents 设计少量可复现的金融研究实验，验证 Skills、Supervisor、Subagents、证据和评估方法。"
tags: [Deep Research, Deep Agents, Finance, POC, Evaluation]
---

# 金融研究轻量 POC 方案

## 1. 本篇目标：验证架构假设，而不是建设平台

POC 的问题不是“能不能写出一个复杂 Agent 系统”，而是：

1. Deep Agents 能否承载我们需要的长流程研究任务？
2. Method Catalog 和 Skills 是否比一个超长 System Prompt 更容易维护？
3. 哪些任务适合 Single Agent，哪些值得使用固定或动态 Subagents？
4. Research Plan 是否需要显式 DAG，还是 Recipe + Supervisor + To-do 足以覆盖早期场景？
5. S3 / DuckDB / 原始文件工具如何提供证据和确定性数字？
6. LangSmith Trace 和简单 Rubric 能否帮助定位方法选择和研究质量的问题？

本阶段以 LangChain Deep Agents SDK 为基础框架。优先采用 JavaScript / TypeScript SDK 的官方接口作为实验入口，但文章以配置、架构图、实验方案和观察结果为主要交付，不要求开发完整代码项目。

## 2. POC 范围

### 研究任务

选取三家公开上市公司，覆盖最近 2–4 个可比季度：

> 比较公司的收入、毛利率和关键经营指标变化，结合财报与管理层公开表述，解释主要变化，并列出数字与叙述之间仍需核实的矛盾。

将问题控制在一个清晰的 As-of Date、少量来源和有限预算内。POC 不追求全行业覆盖，也不尝试完整估值模型。

### 必须固定的实验条件

- 公司列表、财报期间和 As-of Date；
- 来源集合与来源许可；
- 模型版本、Temperature 等关键参数；
- 可用 Tools / MCP Server；
- 每次 Run 的 Token、工具调用、文档数或费用预算；
- 输出格式与人工评分 Rubric。

任何对照实验都应尽量只改变一个主要变量。

### 不在范围内

- 完整的多租户平台、账户系统和生产级权限中心；
- 自研通用 Runtime、Scheduler、Event Store、Checkpoint 服务；
- 通用 Method Registry 微服务或 Recipe 编译器；
- 20+ 种任务和方法的全量实现；
- 自动交易、外部写入或其他有副作用工具；
- 以报告篇幅或 Agent 数量作为质量指标。

## 3. 参考架构

~~~mermaid
flowchart TD
  U[Research Request] --> P[Deterministic Preflight]
  P --> S[Deep Agents Supervisor]
  S --> SK[Skills / Method Catalog]
  S --> A1[Filings Researcher]
  S --> A2[Financial Data Analyst]
  S --> A3[Skeptical Reviewer]
  SK --> T[Read-only Tools / MCP]
  A1 --> FS[Deep Agents Virtual Filesystem]
  A2 --> FS
  A3 --> FS
  T --> D[S3 Source Files]
  T --> Q[DuckDB Financial Queries]
  FS --> R[Evidence + Claims + Draft Report]
  S --> LG[LangGraph State / Checkpoint / Interrupt]
  S --> LS[LangSmith Trace / Evaluation]
  R --> H[Human Review]
~~~

说明：

- **Deep Agents Supervisor** 负责理解请求、决定是否委派、整合子任务和形成答案。
- **Skills** 保存可复用的研究方法、步骤、标准、参考资料和工具使用说明。
- **Subagents** 只在任务相对独立、上下文隔离或并行能带来明确收益时使用。
- **Tools / MCP** 负责来源检索、文件读取、DuckDB 查询和确定性计算。
- **Virtual Filesystem** 用于研究过程中的工作材料和大结果卸载；不要将其自动视为权威数据仓库。
- **LangGraph** 提供底层运行状态与 Checkpoint 等能力。
- **LangSmith** 用于观察执行过程和评估实验结果。
- **S3 / DuckDB** 是数据与分析平面，不是另建一套 Agent Runtime。

## 4. 只准备少量 Skills

POC 第一轮控制在 3 个核心 Skill：

| Skill | 负责什么 | 主要输入 | 主要输出 |
|---|---|---|---|
| filings-research | 查找并阅读财报、公告、管理层公开表述 | 公司、期间、As-of、来源策略 | 来源清单、摘录、原文定位 |
| financial-metrics-review | 通过只读数据工具核对指标、单位、期间和公式 | 标准化财务数据 / DuckDB 查询结果 | Metric Trace、可复算数字 |
| evidence-and-contradiction-review | 检查 Claim 是否有证据、是否存在冲突或缺口 | Claims、Evidence、Metric Trace | 支持/反驳/未知状态、待核实项 |

Skill 应把稳定的专业方法和约束放在文件中；实时数据通过 Tool 获取；计算通过确定性工具完成。不要把会变化的财报数字写进 Skill，也不要将每一条提示语都拆成 Skill。

## 5. 五个小实验

### Experiment A：Single Agent Baseline

- 一个 Supervisor，不声明专业 Subagents。
- 提供相同的只读检索和金融数据工具。
- 允许它自行拆分研究步骤，但先不启用额外角色。
- 记录是否出现来源遗漏、重复检索、数值混淆和证据交接问题。

目标：建立可比较的最小基线，不追求最复杂的工作流。

### Experiment B：Skills vs. Long Prompt

对比两种知识组织方式：

- A 组：将全部研究规则放在一个较长的 System Prompt。
- B 组：基础指令简短，按需加载 3 个 Skills。

观察：上下文占用、任务成功率、Skill 加载正确性、工具使用、报告质量和维护难度。

判断标准不是 Skill 越多越好；只有在重复使用和专业边界清晰时才应形成 Skill。

### Experiment C：Fixed Subagents vs. Dynamic Delegation

对比：

1. Single Agent；
2. 固定三个角色：Filings Researcher、Financial Data Analyst、Skeptical Reviewer；
3. 允许 Supervisor 根据任务动态调用通用或定制 Subagent。

重点观察并行收益是否大于委派、上下文传递、结果合并、重复检索和矛盾消解的成本。

### Experiment D：Sequential vs. Fan-out / Fan-in

使用同一组公司研究任务：

- Sequential：逐家公司完成资料和指标核对后再汇总。
- Fan-out / Fan-in：公司之间并行研究，最后统一比较。

只有在子任务具备独立输入、独立输出、明确边界时才进行 Fan-out。需要依赖前一步结果的任务应保留顺序。

### Experiment E：Evidence / Numeric Verification

- 抽取报告中的 10–20 个关键 Claim。
- 人工确认原始来源与对应文本位置。
- 抽取 5–10 个关键数字，用 DuckDB 或独立计算复算。
- 测试不同财报口径、单位、期间、重述和 As-of 截止。
- 检查 Reviewer 能否找出无来源陈述、错误计算和相互矛盾的资料。

目标：确认框架的 Agent 能力没有替代金融研究所需的证据和计算责任。

## 6. Research Plan 的表达方式

POC 不需要自研 DSL。每个 Recipe 先用 Markdown 表格表达：

| 步骤 | 研究动作 | 前置条件 | 交付物 | 完成条件 |
|---|---|---|---|---|
| 1 | 明确公司、期间、As-of 与来源范围 | 用户请求 | Research Scope | 约束无歧义 |
| 2 | 获取原始财报与公告 | Scope 已确认 | Source Inventory | 覆盖必需期间 |
| 3 | 查询并标准化财务数据 | 数据权限已确认 | Metric Table | 单位/币种/期间明确 |
| 4 | 分析管理层表述 | 原始文本已获取 | Claim List | 关键 Claim 有原文定位 |
| 5 | 核对数字与叙述 | Claim 与 Metric 已准备 | Reconciliation | 冲突和未知项明确 |
| 6 | 整合报告并人工审阅 | 上述步骤完成 | Research Memo | 引用完整、限制透明 |

如果 Supervisor 的动态计划难以复现，可以先把这张表作为固定 Recipe；若未来出现严格依赖、并发和重试控制需求，再评估是否需要显式 LangGraph Workflow。

## 7. 数据、工具和安全边界

- 原始财报、公告、文档快照放入 S3 或本地只读资料目录。
- 财务数据以只读 Parquet / DuckDB 查询提供给 Agent。
- 检索与文件工具只开放 POC 必需的来源和目录。
- 关键 As-of 检查应在数据查询工具或数据准备环节执行，不能只依赖 Prompt。
- 默认不提供 Shell、文件覆盖、外部写入或交易类工具。
- 来源许可、使用条款和公开/授权边界在实验前记录。
- Deep Agents 文件系统权限并不自动等于所有 Sandbox 执行权限；POC 不应开放未经审查的任意命令执行。
- Agent Memory、Thread State 和临时工作文件不能作为金融事实的最终依据。

## 8. Evaluation：小数据集、明确 Rubric

第一轮准备 10–20 个研究问题即可。每个问题至少标注：

- 问题范围、公司、期间和 As-of；
- 必需来源；
- 必须回答的 Claim；
- 关键数字与复算口径；
- 接受的研究方法和不可接受的错误；
- 预算上限；
- 人工评分说明。

评分分开记录：

| 维度 | 评价方式 |
|---|---|
| Task Completion | 是否回答用户问题，是否漏掉必需部分 |
| Evidence Coverage | 必需来源和关键事实是否覆盖 |
| Citation Quality | 引用是否真实、准确、能支持 Claim |
| Numeric Accuracy | 公式、单位、币种和期间是否正确 |
| Contradiction Handling | 是否保留反证、不确定性和口径差异 |
| Cost / Latency | Token、Tool Calls、总费用、耗时 |
| Workflow Efficiency | 是否存在不必要的委派、重复检索和冗余步骤 |
| Reviewability | 人类能否复核结论和来源 |

优先使用确定性检查和人工抽样。LLM-as-Judge 可以辅助整理，但金融关键数字和重大 Claim 不应只由另一个 LLM 判分。

## 9. 记录每次实验

建议统一记录：

- Experiment ID、日期和负责人；
- Question / Scope / As-of；
- Deep Agents SDK 与 LangChain 相关版本；
- Model、Prompt、Skill 和 Subagent 配置版本；
- Tool / MCP 清单；
- 输入资料快照；
- Budget 和实际消耗；
- LangSmith Trace URL；
- 输出文件与 Evidence 清单；
- 人工评分、失败案例和结论；
- 本次实验改变了什么，仍有哪些混杂变量。

## 10. 成功标准与停止条件

POC 成功不代表“多 Agent 一定更好”。它应回答以下问题：

1. Skills 是否改善专业知识组织和重复使用？
2. Subagents 是否在可并行工作上带来可测量收益？
3. Supervisor 是否能给出可理解的任务拆解和理由？
4. Evidence / Metric 工具是否减少不可核验的结论和财务数字错误？
5. LangSmith 是否足以支持第一轮实验观察和回归比较？
6. 哪些复杂能力可以直接使用 Deep Agents，哪些确实需要自定义 LangGraph？

当某个实验没有显示可重复收益时，保留更简单的方案。小样本只能提供方向性证据，不能宣称已证明对所有金融研究任务有效。

## 参考

- [Deep Agents Overview — JavaScript](https://docs.langchain.com/oss/javascript/deepagents/overview)
- [Deep Agents Customization](https://docs.langchain.com/oss/javascript/deepagents/customization)
- [Deep Agents Skills](https://docs.langchain.com/oss/javascript/deepagents/skills)
- [Deep Agents Subagents](https://docs.langchain.com/oss/javascript/deepagents/subagents)
- [LangGraph Checkpointers](https://docs.langchain.com/oss/javascript/langgraph/checkpointers)
- [LangSmith Evaluation Types](https://docs.langchain.com/langsmith/evaluation-types)

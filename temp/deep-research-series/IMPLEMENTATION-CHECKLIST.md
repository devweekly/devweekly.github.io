---
title: "Deep Research 研究与 POC 总 Checklist"
date: 2026-12-26
description: "以 LangChain Deep Agents 为基础框架，跟踪金融 Deep Research 的架构研究、方法论文章、轻量 POC 和评估任务。"
tags: [Deep Research, Deep Agents, Checklist, Research, POC]
---

# Deep Research 研究与 POC 总 Checklist

> 本清单是系列文章和 POC 的唯一进度入口。目标是形成可解释、可比较、可复用的架构方法论；不是建设生产级 Deep Research 平台。

## 0. 项目范围与约束

### 本阶段要交付

- 架构设计：说明 Deep Agents、Research Method、Task Router、Recipe、Evidence、Evaluation 的职责边界。
- 文章系列：把架构决策、方法分类、研究工作流、金融领域约束和评估方法拆成可独立阅读的专题。
- 轻量 POC：通过少量真实研究任务验证 Skills、Supervisor、Subagents、工具和评估是否带来收益。
- 实验记录：保存输入问题、来源、Agent 配置、执行轨迹、预算、质量评分和失败样例。
- 决策记录：说明采用或拒绝某种架构的证据和原因。

### 明确不做

- 不开发自有的通用 Research Runtime / Scheduler / Event Store。
- 不开发自有 Method Registry 服务、通用 DSL 或 DAG Compiler。
- 不实现完整的 Provider Adapter 平台和多云部署。
- 不一次性实现 20 种 Task、18 种 Workflow、20 种 Retrieval。
- 不建设完整生产 UI、权限中心、租户系统、分布式队列或高可用控制面。
- 不以大量 TypeScript / Python 代码作为进度或完成标准。

确有必要时允许使用 Deep Agents 官方 SDK、LangSmith UI、现成 MCP Server 和少量配置/胶水；只写验证假设所需的最少内容，不把 POC 扩展成产品工程。

## 1. 架构基线

核心技术选择：

- **Agent Harness：LangChain Deep Agents**，作为研究 Agent 的主要框架。
- **Agent Runtime：Deep Agents 底层使用 LangGraph**，优先采用其已有 State、Checkpoint、Streaming 和 Interrupt 能力，不自建同类基础设施。
- **Model / Tool Integration：LangChain 模型与工具接口、MCP**，POC 先固定一个主要模型供应商和最少的数据工具。
- **Observability / Evals：LangSmith**，用于 Trace、Dataset、Experiment 和离线评估。
- **Research Data Plane：S3 + DuckDB**，S3 保存原始文件和研究工件；DuckDB 提供只读金融数据查询与确定性计算。两者不是 Agent Runtime。
- **Research Artifacts：Markdown / JSON / CSV**，先用文件工件表达 Evidence、Claim、Metric Trace、Research Plan 和结果。

### 1.1 核心边界

- [x] 确认 Deep Agents 是本系列 POC 的基础 Agent Harness，而不是普通的可选 Provider。
- [x] 确认 Research Method 是研究策略；Deep Agents Skill 是把策略、指令、参考资料和工具使用方法打包的可加载能力。
- [x] 确认 Task Router 是决策职责：规则预路由 + Supervisor 结构化建议；不另建独立路由服务。
- [x] 确认 Recipe 是可审阅的研究流程模板；POC 阶段不用自建 DSL / Compiler。
- [x] 确认 Runtime 采用 Deep Agents + LangGraph 已有能力；只有证明框架不能满足需求时才考虑自定义 LangGraph Graph。
- [x] 确认 LangSmith 是观察和评估方案，不把 Trace 当作金融 Evidence 的权威来源。
- [~] 专题文章已对齐 Deep Agents；总体架构 SVG / HTML 和全目录一致性检查仍待完成。

## 2. Deep Agents 框架研究

- [x] 阅读 Deep Agents 官方 Overview 和 JavaScript / TypeScript SDK 入口。
- [x] 梳理 Agent Harness、LangChain、LangGraph、LangSmith 的分层关系。
- [x] 梳理 Skills 的渐进式加载、Memory、虚拟文件系统与 Backend。
- [x] 梳理 Subagents：通用委派、定制角色、同步/异步委派的适用条件。
- [x] 梳理 Task Planning 是可选能力，不假设默认自动提供 To-do 工具。
- [x] 梳理 Checkpointer、Thread、Interrupt、恢复和 Human-in-the-loop 的边界。
- [ ] 补充 POC 实测时采用的 Deep Agents SDK / LangChain / LangGraph 版本、运行方式及限制记录。
- [ ] 对 POC 会用到的工具、MCP、文件后端和权限配置做一次最小实测。
- [x] 已在架构文章中记录文件系统权限与 Sandbox 执行权限的边界；实际配置与实测仍待 POC。
- [x] 已通过 ADR 记录优先自托管 SDK、将 Managed Agents 留作后续部署选项的理由。

## 3. 文章系列调整

- [x] 建立 01–08 专题文章初稿。
- [x] 01 Method Registry：已补充 Method Catalog + Deep Agents Skills 的轻量映射。
- [x] 02 Task Router：已补充规则预路由 + Deep Agents Supervisor 和决策记录要求。
- [x] 03 Recipe Compiler：已明确用可读 Recipe / Research Plan，暂不开发 DSL / Compiler。
- [x] 04 Runtime Executor：已区分 Deep Agents / LangGraph 已有能力和金融业务侧责任。
- [x] 05 金融 Recipe Library：已增加首批金融 Skill 映射。
- [x] 06 Router Evals：已补充 LangSmith Trace / Dataset / Experiment 的轻量评估流程。
- [x] 07 Provider / Tool Adapter：已明确 Deep Agents 是基础 Harness，模型和工具通过 LangChain / MCP 接入。
- [x] 08 POC Blueprint：已重写为无生产代码目标的金融研究 POC 设计手册。
- [x] 09 Deep Agents Framework Mapping：已建立框架能力、研究架构和 POC 取舍专题文章。
- [x] 已补充 ADR-001：采用 Deep Agents 作为主要 Harness。
- [x] 已补充 ADR-002：POC 阶段不自建 Runtime / Registry 服务 / Recipe Compiler。
- [x] 更新总体架构 SVG / HTML，现已明确 Deep Agents Harness、LangGraph Runtime、数据平面和 LangSmith。
- [x] 已逐项核对系列文章、总体 POC 文章、内部链接、方法状态枚举和架构 SVG / HTML 一致性。

- [x] 已建立 POC 实验矩阵、金融研究评分 Rubric 和 Scenario Scope 模板。
- [x] 已建立 5 项金融研究 Method Catalog。
- [x] 已建立 3 项 Deep Agents Skill 草案（filings-research / financial-metrics-review / evidence-and-contradiction-review）。
- [x] 已建立 Earnings Review 与 Peer Comparison 两个 Recipe。
- [x] 已建立 Deep Agents Supervisor Routing Policy。
- [x] 已建立 Supervisor 基础 Prompt 和三个 Subagent 角色 Prompt 草案。

## 4. 轻量 POC：只验证关键假设

### POC-0：数据与任务准备

- [ ] 选择 3 家上市公司、2–4 个季度、一个固定 As-of Date。
- [ ] 准备少量公开财报/公告/业绩说明会材料，以及对应的结构化财务数据。
- [ ] 固定相同的问题、来源范围、模型、工具和每次运行的预算上限。
- [ ] 准备一份人工核对的关键数字与证据清单，作为最小 Ground Truth。
- [ ] 写清楚来源许可、发布时间和 As-of 规则；POC 不接入未授权付费数据。

### POC-1：Single Deep Agent Baseline

- [ ] 使用一个 Deep Agent + 基础只读工具完成一项公司财务与经营表述研究。
- [ ] 记录 Agent 是否能自行分解步骤、保存中间资料、引用来源并生成报告。
- [ ] 保存 LangSmith Trace、成本、耗时、工具调用和输出工件。
- [ ] 记录最明显的遗漏、错误、上下文污染和重复搜索问题。

### POC-2：Skills / Progressive Disclosure

- [x] 已建立 3 项 Markdown Skill 草案：财报资料研究、财务指标核对、证据与矛盾审查；Deep Agents 实际加载和效果比较待 POC。
- [ ] 对比“长 System Prompt 一次性塞入全部规则”与“按任务加载 Skills”。
- [ ] 观察上下文长度、工具选择、任务完成率、引用质量和维护成本。
- [x] 已在 Skill 草案与 POC 文档中区分 Skill 指令、只读 Tool / MCP 和参考资料。

### POC-3：Subagent / Workflow 对比

- [ ] 对比 Single Agent、固定专家 Subagents、动态委派三种方式。
- [ ] 角色只保留少量：Financial Data Analyst、Filings Researcher、Skeptical Reviewer。
- [ ] 另选一个真正可拆分的多公司任务，比较 Sequential 与 Fan-out / Fan-in。
- [ ] 对比 Map-Reduce 是否带来收益；不因“可并行”就默认使用多 Agent。
- [ ] 记录共享文件、上下文交接、重复检索、结果冲突和合并成本。

### POC-4：Evidence / Financial Data

- [ ] 将 S3 文件和 DuckDB 查询以只读工具 / MCP 的方式提供给 Deep Agent。
- [ ] 对比模型直接回答与 DuckDB 确定性计算的数值差异。
- [ ] 检查 Evidence 是否能定位到原始来源、页码/段落、期间和发布时间。
- [ ] 测试 As-of / Point-in-Time 约束是否在数据工具层执行，而不仅写在 Prompt 中。
- [ ] 人工检查至少一轮矛盾证据和不确定结论。

### POC-5：LangSmith Evaluation

- [ ] 建立 10–20 条小型研究测试集，先不追求大规模 Benchmark。
- [ ] 为每个问题准备必需 Claim、关键 Evidence、数字答案和评分 Rubric。
- [ ] 运行不同 Agent 配置，尽量保持模型、工具、资料和预算一致。
- [ ] 分开评分任务完成度、Evidence、数值、引用、研究质量、成本和时延。
- [ ] 将失败样例回流到 Skill、Router Rule、Recipe 和工具说明。
- [ ] 输出实验结论、置信边界和下一轮实验建议，不把小样本结果夸大为普遍结论。

## 5. 方法论与研究结论

- [x] 已建立何时使用 Single Agent、Sequential、Fan-out/Fan-in、Map-Reduce 和 Dynamic Subagents 的路由决策表。
- [x] 已通过 Method Catalog、金融 Skills 和 POC Rubric 定义确定性 SQL / DuckDB、LLM 与人工复核的初始边界。
- [x] 已定义第一批 Skill 粒度、命名、输入输出、引用资料和版本注意事项。
- [x] 已定义 Supervisor 职责、路由优先级、决策记录和降级原则。
- [x] 已在 3 个 Skill、POC Rubric 和 Method Catalog 中定义 Evidence / Claim / Metric Trace 的最小记录要求。
- [x] 已在 Earnings Review / Peer Comparison Recipe 中定义覆盖、证据、预算和不确定性 Stop Condition。
- [ ] 用 POC 的真实 Trace 与人工检查结果更新方法论，不凭经验假设实验结论。

## 6. 完成定义

一项任务只有在以下条件同时满足时才可勾选：

1. 对应文章、图或实验记录已写入系列目录。
2. 文档中区分了事实、设计假设和待验证问题。
3. 如涉及 POC，已保存输入、配置、Trace、结果和评分记录。
4. 已记录失败案例和不能得出的结论。
5. 索引和交叉链接已更新。

**代码不是本清单的验收对象。** 若某个轻量 POC 必须依赖最少配置或工具定义，只把它作为实验材料，不扩展成生产实现。

## 7. 官方参考

- [Deep Agents Overview — JavaScript](https://docs.langchain.com/oss/javascript/deepagents/overview)
- [Deep Agents Customization — JavaScript](https://docs.langchain.com/oss/javascript/deepagents/customization)
- [LangGraph Checkpointers — JavaScript](https://docs.langchain.com/oss/javascript/langgraph/checkpointers)
- [LangSmith Evaluation Types](https://docs.langchain.com/langsmith/evaluation-types)
- [LangChain: Runtimes, Frameworks, and Harnesses](https://docs.langchain.com/oss/javascript/concepts/products)

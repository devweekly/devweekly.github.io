---
title: "Deep Research 生产落地系列 02：任务分派与 Deep Agents Supervisor"
date: 2026-12-26
description: "说明如何依据业务请求、权限、来源和预算安排工作，并决定何时使用 Skills 或 Subagents。"
tags: [Deep Research, Deep Agents, Supervisor, Routing, Finance]
---

# 任务分派与 Deep Agents Supervisor

## 1. 任务分派要解决的业务问题

收到请求后，首先判断：
- 用户到底要解决什么问题？
- 涉及哪些公司、期间和业务范围？
- 哪些资料可以使用？
- 是否需要检索、计算、比较或复核？
- 现有工具能否完成？
- 是否真的需要多个 Agent 协作？

首期采用轻量预检查和 Deep Agents Supervisor，不另外开发 Router 服务。

## 2. 两步完成分派

### 第一步：入口预检查

这一步由调用 Deep Agents 的业务入口或服务端完成，不需要另建 Router 微服务。它只整理确定事实、拒绝越权请求并检查必需输入，不负责替用户解释投资问题。

- 公司名称、Ticker、CIK 等主体标识；
- 财年、季度、As-of Date；
- 来源范围和使用限制；
- 结果格式、语言和交付时间；
- 用户和团队的数据访问权限；
- 模型、工具和预算是否可用；
- 本次请求对应的 source_policy_version、metric_dictionary_version 和数据快照（如已有）。

预检查至少产生一份可审计的任务摘要：用户原始问题、解析出的公司与期间、As-of 时区、允许来源、必需输出、预算、缺失字段、权限检查结果和 run_id。缺少会改变研究范围的公司或期间时暂停询问；不能确定是否有权限、来源许可或公开时间时直接阻断相关读取，不让 Supervisor 自行放行。

例如用户要求“比较 Microsoft、Amazon 和 Alphabet 2025 Q3 云业务增长”，预检查应确认三家公司主体、各自真实财季和期末日期、As-of、指标范围及官方来源白名单。不能只把“2025 Q3”字符串传给模型，就假定三家公司的财季完全相同。

这一步不负责分析结论。权限、来源许可、As-of 和工具调用限制必须由服务端执行，不能依靠模型遵守 Prompt。

### 第二步：Deep Agents Supervisor 安排工作

Supervisor 根据业务请求决定：
- 直接使用工具回答，还是加载某项 Skill；
- 使用 Earnings Review 还是 Peer Comparison Recipe；
- 哪些子任务需要独立处理；
- 是否需要独立 Reviewer；
- 哪些步骤需要调用 Snowflake 数据 Tool 或确定性计算；
- 哪些结果需要人工审核。

Supervisor 负责组织工作，不负责批准自己的权限，也不替业务负责人作最终判断。

## 3. 任务分派先看工作类型和风险

不需要为每种用户请求创建一个专门 Agent。先判断任务是否有确定答案、是否需要查资料、是否需要计算，以及是否存在必须人工处理的限制：

- **单个事实或数字：** 直接查批准来源，给出原文位置；需要计算时再调用确定性工具。
- **单公司业绩回顾：** 采用 Earnings Review，按规定期间取数和复核。
- **多家公司比较：** 分公司收集资料，再按同一指标定义核对；定义不同就保留不可比状态。
- **重大结论：** 由独立 Reviewer 查找反向证据；不能只让 Reviewer 重述主 Agent 的结论。
- **输入、权限或公开时间有问题：** 暂停相关读取或结论，先解决问题。

详细分派矩阵和优先级维护在[任务分派规则](./production-playbook/routing-policy.md)，本篇只说明判断顺序，不再复制一份平行规则表。

## 4. 什么时候使用 Subagents

适合委派的工作：
- 不同公司的披露资料可以独立收集；
- 多个业务主题有明确边界；
- 独立 Reviewer 可以在不受主结论影响的情况下查找反证。

不适合委派的工作：
- 单个数字查询；
- 一条简单公式；
- 必须共享同一组未完成上下文的连续步骤；
- 需要多个 Agent 同时修改同一份文件或数据表；
- 不能明确规定输出格式和完成条件的任务。

增加 Subagent 的目的应是缩短交付时间或降低遗漏，而不是增加架构复杂度。

## 5. 专业角色

首期只保留三个角色：

| 角色 | 负责工作 | 输出 |
|---|---|---|
| Filings Researcher | 找到原始披露并摘录关键内容 | 来源清单和引用位置 |
| Financial Data Analyst | 核对报表、指标和公式 | 指标表和计算说明 |
| Skeptical Reviewer | 独立检查反向证据和过度推断 | 审阅意见和未解决问题 |

Supervisor 负责分配任务、检查输出格式、处理冲突并形成报告。

## 6. Supervisor 必须检查的事项

- 任务范围有没有偏离用户要求；
- 每个子任务是否有明确的输入和输出；
- 工具调用是否在权限和预算内；
- 财务数字是否经过确定性核验；
- 重要结论是否有来源；
- 子任务输出是否重复或互相矛盾；
- 未完成事项是否如实说明；
- 哪些部分必须等待人工批准。

## 7. 失败时如何处理

| 情况 | 处理方式 |
|---|---|
| 公司或期间不明确 | 仅在会改变结果时向用户确认 |
| 来源无法访问 | 说明无法访问，尝试批准的替代来源 |
| 未找到披露 | 区分未检索、未披露和来源不可用 |
| 工具失败 | 有限重试，保留错误原因 |
| 预算接近上限 | 停止非必要检索，优先完成已核实部分 |
| 专家输出冲突 | 回到原始来源和计算，不按 Agent 投票 |
| 重大结论缺证 | 标记待核实，不进入确定结论 |

## 8. 当前实施边界

首期只需要业务入口完成身份、输入、权限、来源和预算预检查，再由 Deep Agents Supervisor 安排研究步骤。预检查结果应进入 Run Record；Supervisor 的计划和工具执行记录进入运行追踪。两者不是两套 Router。

现阶段没有独立 Router 服务，也没有自动路由准确率数据。只有真实运行中出现可重复的错误分派，并且通过修改输入校验、Skill 或工具描述仍无法解决时，才考虑增加程序化规则或 Deep Agents 之外的辅助 LangGraph 流程；LangGraph 不替代 Deep Agents Runtime。

## 实施资料

- [任务分派规则](./production-playbook/routing-policy.md)
- [Supervisor 指令](./production-playbook/prompts/supervisor.md)
- [Skills 目录](./production-playbook/skills/README.md)
- [报告验证用例](./production-playbook/report-validation-cases.md)
- [生产落地 Checklist](./IMPLEMENTATION-CHECKLIST.md)

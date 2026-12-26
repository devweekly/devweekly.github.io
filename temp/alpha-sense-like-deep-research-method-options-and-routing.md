---
title: "金融 Deep Research：生产任务分派与方法使用指南"
date: 2026-12-26
description: "将历史方法目录收敛为 Deep Agents Supervisor 可直接使用的业务方法和分派规则。"
tags: [Finance, Deep Research, Deep Agents, Routing, Production]
---

# 金融 Deep Research：生产任务分派与方法使用指南

本文件此前包含完整 Task Archetype、Workflow、Retrieval、Analysis Operator、Agent Topology 和 Method Portfolio 选项。该目录适合作为背景参考，但不应被理解成需要全部实现的生产功能清单。

当前实际使用的方法以高频业务工作为起点，统一维护在生产业务手册中。

## 当前分派规则

**[任务分派与 Deep Agents Supervisor](./deep-research-series/02-task-router.md)**

Supervisor 根据用户任务选择现有 Skills 和 Recipes；确定性预检查负责主体、期间、As-of、来源许可、权限和预算；财务计算交由 DuckDB 或确定性工具。

## 当前方法目录

**[金融研究业务方法目录](./deep-research-series/production-playbook/method-catalog.md)**

首批方法：
- 一手披露检索；
- 财务指标核验；
- 管理层表述变化；
- 同行可比性检查；
- 结论与反向证据审查。

首批完整业务流程：
- Earnings Review；
- Peer Comparison。

## 方法的使用原则

- 单个事实或数字查询直接使用工具，不启动多 Agent。
- 单公司财报跟踪使用 Earnings Review。
- 多公司比较先分别取得原始数据，再统一口径。
- 多个独立公司或主题确有并行价值时才委派 Subagents。
- 数字和公式由确定性工具计算。
- 重大结论由独立 Reviewer 和业务负责人复核。
- 只为实际使用且有明确验收标准的工作维护 Skill / Recipe。

## 生产架构与业务材料

- [总索引](./deep-research-series/README.md)
- [生产业务手册](./deep-research-series/production-playbook/README.md)
- [业务质量验收](./deep-research-series/production-playbook/acceptance.md)
- [生产架构图册](./deep-research-series/diagrams/README.md)

历史 Options 可作为未来需求讨论材料，不作为当前功能承诺或开发排期。

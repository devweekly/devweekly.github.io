---
title: "Deep Research 生产落地系列 01：研究方法与 Deep Agents Skills"
date: 2026-12-26
description: "把高频财务研究工作整理成可复用的方法说明和 Deep Agents Skills，减少重复操作与报告差异。"
tags: [Deep Research, Deep Agents, Skills, Finance, Operations]
---

# 研究方法与 Deep Agents Skills

## 1. 为什么要把方法整理出来

一份财报分析通常会反复经历相同工作：找原始披露、核对指标、比较期间、解释变化、检查引用。若每次都从头写指令，不同分析师和 Agent 的执行步骤容易不同，遗漏也难以复盘。

首期不需要开发方法管理服务。维护一份业务方法目录，再将常用步骤整理成 Deep Agents Skills 即可。

## 2. 四种东西，各自负责什么

| 名称 | 作用 | 示例 |
|---|---|---|
| Method | 描述一项工作怎么做、何时适用、做到什么程度 | 财务指标核验 |
| Skill | 让 Deep Agents 按统一步骤完成一类工作 | financial-metrics-review |
| Tool / MCP | 连接真实数据或执行确定性操作 | Snowflake 参数化查询、SEC / IR 原文读取（可选） |
| Recipe | 将多项工作组合成完整业务流程 | Earnings Review |

一个 Skill 可以使用多个 Tool，也可以组合数项 Method；一个 Recipe 则可以调用多个 Skills。

**Skill 不等于数据权限。** Skill 说明如何工作，工具服务端才负责确认用户是否有权读取某个来源或文件。

## 3. 方法目录与 Skills 的对应关系

首批研究工作会反复用到五种方法，但不需要把每种方法都做成独立 Skill：

| 研究工作 | 解决的问题 | 当前承载方式 |
|---|---|---|
| 一手披露检索 | 找到原始文件和准确位置 | filings-research Skill |
| 财务指标核验 | 对齐口径并复算数字 | financial-metrics-review Skill |
| 管理层表述变化 | 比较跨期原文和指引 | Earnings Review 中的分析步骤 |
| 同行可比性检查 | 判断公司和分部是否能放在一起比较 | Peer Comparison Recipe + 指标字典 |
| 结论与反向证据审查 | 检查重要 Claim 是否有支持和反证 | evidence-and-contradiction-review Skill |

方法的输入、步骤、交付物和常见错误集中维护在[金融研究业务方法目录](./production-playbook/method-catalog.md)。这里不再复制一份详细步骤，避免方法更新后文章和实际 Skill 各说各话。

## 4. 当前配置的三个 Skills

| Skill | 负责内容 | 主要工具 |
|---|---|---|
| filings-research | 找到原始披露并准确定位内容 | SEC / IR Search、文件读取 |
| financial-metrics-review | 核对口径、期间和数字 | Snowflake / 确定性计算工具 |
| evidence-and-contradiction-review | 检查结论、来源和反向证据 | Evidence Lookup、Search、文件读取 |

三个实际维护的 Skill 文件分别写明适用场景、输入、步骤、输出、检查要求和工具边界。共享的财务定义不复制到 Skill 里，统一引用[指标字典](./production-playbook/metric-dictionary.md)、[数据与证据契约](./production-playbook/data-contracts.md)和[As-of 规则](./production-playbook/as-of-and-period-rules.md)。目前仓库没有单独的 references 目录，不应在文章中暗示它已经存在。

## 5. Skills 如何按需加载

Deep Agents Skills 支持渐进式加载：Agent 先看到 Skill 的名称和简介；任务匹配后再读取完整指令；只有需要时才打开参考资料。

实际使用时：
- 单个数字查询不加载整套财报研究材料；
- 财报分析加载披露检索和财务核验；
- 重要结论审阅再加载反向证据检查；
- Tool Schema 和数据权限由工具层管理，不写成 Skill 的“安全承诺”。

## 6. 什么情况下新增 Skill

不是每个分析步骤都要做成一个 Skill。满足以下条件再新增：
- 多个业务任务会重复使用；
- 输入和输出边界清楚；
- 有明确的业务负责人；
- 有可检查的完成标准；
- 能减少重复指令或报告返工。

短期、一次性的分析步骤留在 Recipe 中即可。

## 7. 维护方式

每个 Skill 由对应业务负责人维护。更新时记录版本、变更原因、适用范围和影响的 Recipe。重大修改先在实际报告中复核，再推广到团队。

推荐阅读：
- [Deep Agents Skills 官方说明](https://docs.langchain.com/oss/javascript/deepagents/skills)
- [Deep Agents Overview](https://docs.langchain.com/oss/javascript/deepagents/overview)

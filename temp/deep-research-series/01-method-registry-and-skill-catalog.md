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
| Tool / MCP | 连接真实数据或执行确定性操作 | SEC 文件读取、DuckDB 查询 |
| Recipe | 将多项工作组合成完整业务流程 | Earnings Review |

一个 Skill 可以使用多个 Tool，也可以组合数项 Method；一个 Recipe 则可以调用多个 Skills。

**Skill 不等于数据权限。** Skill 说明如何工作，工具服务端才负责确认用户是否有权读取某个来源或文件。

## 3. 首批业务方法

### 一手披露检索

**适用：** 找财报、公告、投资者材料和管理层公开表述。

工作步骤：
1. 确认公司主体、报告期间和 As-of。
2. 优先定位 SEC 和公司 Investor Relations 原始资料。
3. 记录公告发布时间、报告期、文件版本和来源 URL。
4. 摘录原文时保留章节、表格、页码或段落位置。
5. 标注资料缺失、访问失败和未披露项目。

**交付：** 来源清单、原文摘录、缺失资料说明。

### 财务指标核验

**适用：** 收入、利润率、同比增长、现金流、CapEx 和分部业绩。

工作步骤：
1. 确认指标定义、单位、币种和期间。
2. 取得原始报表值。
3. 用 SQL / DuckDB 或确定性计算工具复算。
4. 检查累计值与单季度值、GAAP 与 Non-GAAP 的区别。
5. 将公式、输入数据和原始来源一起保存。

**交付：** 可复算指标表和口径说明。

### 管理层表述变化

**适用：** 比较不同季度对需求、订单、价格、产能、资本投入和风险的描述。

工作步骤：
1. 选择明确主题和比较期间。
2. 按日期整理原文，不只依赖模型摘要。
3. 识别新出现、强化、弱化和不再提及的表述。
4. 对重要变化核对数字、上下文和公司原意。
5. 不把管理层的前瞻表述当作已经实现的事实。

**交付：** 跨期变化摘要和原文出处。

### 同行可比性检查

**适用：** 多家公司财报、业务分部和经营表现对比。

工作步骤：
1. 核对报告期和财年差异。
2. 记录每家公司分部和指标定义。
3. 区分可直接比较、需调整和不可比较的指标。
4. 缺失值保留原因，不自动填零。
5. 对不能统一的口径并列解释，不强行排名。

**交付：** 同行对比表和不可比项目清单。

### 结论与反向证据审查

**适用：** 正式报告中的重要观点、异常数字和可能影响业务判断的结论。

工作步骤：
1. 列出结论所依赖的数字和来源。
2. 独立寻找可能推翻或削弱该结论的信息。
3. 检查时间、口径、样本范围和引用上下文。
4. 将结论标记为支持、部分支持、相矛盾或待核实。
5. 对重大争议交由业务负责人裁定。

**交付：** 审阅意见、反向证据和待核实事项。

## 4. 当前配置的三个 Skills

| Skill | 负责内容 | 主要工具 |
|---|---|---|
| filings-research | 找到原始披露并准确定位内容 | SEC / IR Search、文件读取 |
| financial-metrics-review | 核对口径、期间和数字 | XBRL / DuckDB / 计算工具 |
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

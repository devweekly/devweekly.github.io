# Deep Agents 金融研究 POC：对照实验矩阵

## 固定场景

三家上市公司、2–4 个可比季度、固定 As-of Date；同一组公开来源、数据文件、工具、模型和输出 Rubric。

## 变体矩阵

| 变体 | Agent 组织 | Skill | Subagent | 要验证的问题 |
|---|---|---|---|---|
| A | Single Deep Agent | 无专业 Skill 或最小基础 Skill | 无专业 Subagent | 基础 Harness 能力和基线质量 |
| B | Single Deep Agent | 3 个专业 Skills | 无专业 Subagent | 渐进加载是否优于长 Prompt |
| C | Supervisor + 固定专家 | 同一组 Skills | 固定 2–3 个角色 | 专家分工和隔离上下文是否改善结果 |
| D | Supervisor 动态委派 | 同一组 Skills | 根据任务动态调用 | 动态委派的质量收益能否覆盖复杂度 |
| E | 固定 Recipe / Sequential | 同一组 Skills | 仅在必要步骤委派 | 显式研究流程是否更稳定、可复现 |

## 控制变量

- 同一个问题、公司集合、As-of 和来源快照；
- 同一模型和模型参数；
- 同一工具集合、权限和来源许可；
- 相同的最大 Token / Tool Call / Cost Budget；
- 相同的输出格式和评分 Rubric；
- 每个变体至少重复数次，记录运行间差异；小样本结果仅作方向判断。

## 结果记录

| Experiment | 完成度 | Evidence | Citation | Numeric | Contradictions | Cost | Latency | Reviewer Notes |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| A | 待测 | 待测 | 待测 | 待测 | 待测 | 待测 | 待测 | |
| B | 待测 | 待测 | 待测 | 待测 | 待测 | 待测 | 待测 | |
| C | 待测 | 待测 | 待测 | 待测 | 待测 | 待测 | 待测 | |
| D | 待测 | 待测 | 待测 | 待测 | 待测 | 待测 | 待测 | |
| E | 待测 | 待测 | 待测 | 待测 | 待测 | 待测 | 待测 | |

## 判定原则

- 在质量近似时，选择成本、时延和失败面更小的方案。
- 在预算相同的情况下，只有质量稳定提高才支持增加 Agent 数量或复杂编排。
- 分开评价 Evidence、Citation、Numeric 和研究完整度，不用单一 LLM Judge 分数代替。
- 每个结论标明样本量、重复次数、异常和未控制变量。

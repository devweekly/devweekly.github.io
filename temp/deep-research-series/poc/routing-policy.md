# Deep Agents Supervisor：轻量 Task Routing Policy

本表是给确定性 Preflight 和 Supervisor 使用的路由方法说明，不是独立 Router 服务，也不是完整的 20 种 Task 分类系统。

| 请求形态 | 默认研究路径 | 推荐拓扑 | 何时升级 | 不要做什么 |
|---|---|---|---|---|
| 单一事实 / 单值指标 | 对应只读 Tool / Method | Direct Tool Call | 数据定义不清或来源冲突时增加验证 | 不启动多 Agent |
| 单公司财报分析 | Earnings Review Recipe | Supervisor + Sequential Skills | 多主题独立且资料量较大时委派 Reviewer / Researcher | 不预先建立多个角色 |
| 多公司可比分析 | Peer Comparison Recipe | 按公司 Fan-out / Fan-in（条件满足时） | 公司口径差异或结果冲突时增加 Review | 不把不同期间/口径强制合并 |
| 开放行业 / Thesis 研究 | Landscape Scan → 关键问题分解 | Supervisor 先顺序调查，再选择性 Subagents | 来源异质性和依赖深度明显增加时并行 | 不一上来动态创建大量 Agent |
| 重大 Claim / 相反证据 | Evidence Review | 独立 Skeptical Reviewer | 核心结论可能被反证改变时人工复核 | 不让 Reviewer 只重复主 Agent |
| 财务计算 / 敏感性 | DuckDB / 确定性计算 | Programmatic-first | 数据缺失或指标定义不一致时解释限制 | 不用 LLM 猜测数字 |
| As-of / Point-in-Time 任务 | 严格数据工具过滤 | Preflight + 受限检索 | 时间戳/重述信息不完整时暂停 | 不只在 Prompt 中写截止日期 |
| 穷尽式实体 / 来源搜索 | 定义集合与完成条件 | 有界 Map-Reduce 或受控 Fan-out | 需要去重、实体合并或覆盖验证时扩展 | 不把“搜得更多”当作完成 |

## Supervisor 决策记录必须写明

- 识别的 Task Shape；
- 用户硬约束和 As-of；
- 选中的 Recipe / Methods / Skills；
- 是否使用 Subagents，以及独立性理由；
- 选定拓扑和预算；
- 必需 Evidence 与停止条件；
- 被拒绝方案及其原因；
- 重大假设、歧义和人工审批点。

## 路由优先级

1. 用户明确给出的范围和限制；
2. 来源许可、数据访问、As-of 和只读权限；
3. 任务结构、依赖深度和输出类型；
4. 可用 Method / Skill / Tool；
5. 并行独立性和共享资源冲突；
6. 预算、时延和停止条件。

复杂度高不等于 Agent 数量多。优先选择能满足研究质量要求的最简单拓扑。

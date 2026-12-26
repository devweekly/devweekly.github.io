# Deep Agents 金融研究 Skills

本目录维护当前业务流程使用的 Skills。Skills 的作用是让 Deep Agents 按团队认可的步骤完成重复工作；实际数据访问、计算和权限由 Tool / MCP 服务负责。

## 已配置的 Skills

| Skill | 业务职责 | 典型用途 |
|---|---|---|
| [filings-research](./filings-research/SKILL.md) | 查找、读取和定位公司原始披露 | 财报、公告、电话会、管理层表述 |
| [financial-metrics-review](./financial-metrics-review/SKILL.md) | 核对指标定义、期间、单位和计算 | 财务指标、季度变化、现金流和分部数据 |
| [evidence-and-contradiction-review](./evidence-and-contradiction-review/SKILL.md) | 检查重要结论、来源支持和反向证据 | 正式报告发布前复核 |

## 共享业务契约

三个 Skills 使用同一套业务数据语义，不应各自发明字段或状态：

- [数据与证据契约](../data-contracts.md)：Source、Fact、Metric Trace、Evidence、Claim 和 Run。
- [As-of 与期间语义](../as-of-and-period-rules.md)：公开时间、历史版本、财年和 YTD 处理。
- [金融指标字典](../metric-dictionary.md)：指标 ID、公式、公司 KPI 和可比状态。
- [报告验证用例](../report-validation-cases.md)：Skill 修改后必须覆盖的确定性业务场景。

## 使用方式

- Supervisor 根据任务选择需要的 Skills；不要求每次加载所有 Skills。
- Skill 说明工作方法和输出格式，不储存易变化的财务数字。
- Tool / MCP 负责真实数据查询、文件读取和计算。
- 权限、来源许可、As-of 和只读约束必须在工具或数据服务端执行。
- 多个 Skills 的职责尽量不重叠；重复内容应提取成共享参考资料。
- Skills 修改由业务流程负责人提出，记录版本、变更原因和影响范围。
- 影响财务数字、引用或审批要求的修改，必须通过真实业务报告复核后再发布。

## 新增 Skill 的条件

只有当某项工作重复出现、输入输出明确、能够被业务验收且维护成本低于重复操作时，才新增 Skill。临时步骤优先留在对应 Recipe 中。

参考：[Deep Agents Skills 官方文档](https://docs.langchain.com/oss/javascript/deepagents/skills)。

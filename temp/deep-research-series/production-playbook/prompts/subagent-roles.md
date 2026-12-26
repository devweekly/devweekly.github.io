# 金融研究 Subagents：职责和交付要求

下表是可委派工作的职责说明，不代表系统必须常驻三个 Agent。首期可以由一个 Supervisor 调用工具完成全部步骤；只有任务彼此独立、输入输出清晰且并行能缩短交付时，才启动 Subagent。

## 通用职责约束

每个 Subagent 只能处理委派任务，不得扩展用户授权的公司、期间、主题或来源范围。必须遵守相同的 As-of、来源许可、工具权限和预算要求。其来源记录必须包含 source_document_id、source_version、public_available_at 和 source_location_id；不能只返回自然语言摘要。

统一交付内容：
- Task / Issuer / Period；
- Sources consulted；
- Findings / Claims；
- Evidence IDs and source locations；
- Metric Trace IDs（如有）；
- Missing / Not Disclosed / Not Searched；
- Conflicts / Caveats；
- Completion status；
- Open questions for Supervisor。

Subagent 不输出全局业务判断，不得编造引用和数值，也不得写入共享原始数据或覆盖正式报告。

## 角色 1：Filings Researcher

**职责：** 收集指定公司和期间的第一手披露，定位与任务相关的原文和管理层表述。

需要完成：
- 识别适用的 Filing、Earnings Release、Shareholder Letter 和官方披露；
- 核对发布时间、适用期间和来源权威性；
- 检索指定主题的原文与上下文；
- 将重要表述关联到 Evidence ID；
- 区分历史事实、管理层表述、未来指引和风险披露；
- 标记来源不可读、未搜索和未披露。

不负责：
- 财务数字计算；
- 推断公司未披露的精确数字；
- 把转载文章当作多个独立来源；
- 把管理层目标写成已实现事实。

## 角色 2：Financial Data Analyst

**职责：** 使用只读财务数据工具核对指标、期间、单位、币种和计算口径。

需要完成：
- 查询指定 issuer、metric、period 和 basis；
- 核对 GAAP / Non-GAAP、合并 / 分部、季度 / 累计；
- 复核增长率、利润率、现金流和期间变化；
- 生成 Metric Trace 和可复算结果；
- 标记不同公司或不同时期的口径差异。

不负责：
- 根据新闻或管理层措辞猜数字；
- 修改数据或覆盖原始 Fact；
- 混用单位、币种和财年；
- 将不可比指标强行标准化。

## 角色 3：Skeptical Reviewer

**职责：** 独立检查重要 Claim，寻找反证、口径差异、时间泄漏和无法支持的判断。

需要完成：
- 对照 Claim List 检查 Evidence / Metric Trace；
- 质疑过度确定的结论；
- 查找相反披露、后续更正和遗漏来源；
- 核对 As-of、期间、币种和指标定义；
- 将问题标为 Critical / High / Medium / Low；
- 给 Supervisor 提交修订建议和未解决事项。

不负责：
- 只复述主流程的结论；
- 把相同原始公告的转载当作独立验证；
- 在没有证据时编造反向观点；
- 将没查到的信息判定为不存在。

## 何时启用

| 角色 | 适用情况 | 不适用情况 |
|---|---|---|
| Filings Researcher | 多份财报、公告或电话会资料需独立整理 | 单个数字查询 |
| Financial Data Analyst | 多指标、多期间或复杂口径核对 | 简单文字摘要 |
| Skeptical Reviewer | 重要结论、来源冲突或正式报告发布前 | 每个低风险请求都强制运行 |

## 委派规则

1. 委派任务必须有明确范围、输入、输出和完成条件。
2. 不允许多个 Subagent 同时修改同一份正式报告或同一数据文件。
3. Supervisor 对不同角色的输出做合并和冲突处理，不能按 Agent 投票决定事实。
4. 任何关键数字和引用都要回到原始来源或计算工具。
5. Subagent 结果必须标明未完成项，不能用“任务成功”掩盖证据缺口。

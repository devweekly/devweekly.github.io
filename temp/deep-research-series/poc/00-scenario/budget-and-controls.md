# POC-0：Budget & Experimental Controls

## 1. Fixed Budget Profile（初始值）

下列数字是本 POC 的实验上限，不是 Deep Agents 或供应商的默认限制，也不是行业标准：

| Limit | Initial Cap |
|---|---:|
| Total model tokens (input + output) | 100,000 / Run |
| Total Tool Calls | 60 / Run |
| Unique documents / source files | 45 / Run |
| Maximum elapsed time | 30 minutes / Run |
| Parallel Subagents | 3 |
| Automatic retry | 1 per transient failure |
| Paid data source | 0 |
| Write-capable tools | 0 |

Model ID 和当日价格在实际 POC 开始前固定，并在每条 Run Log 记录。若设置货币成本上限，需用同一模型和当时公开价格计算后再固定；不得在不同实验变体中途更换。

## 2. 每个 Variant 必须固定

- 同一 Research Question、Entity List、Period、As-of；
- 同一文件集合和来源版本；
- 同一模型及模型参数；
- 同一 Skills / Method Catalog（除非实验本身测试是否加载 Skill）；
- 同一 Tool / MCP allowlist；
- 同一预算上限与工具超时；
- 同一输出格式和 Evaluation Rubric；
- 同一事实核验人或采用双人复核流程。

每一轮只变更一个主要实验因子。

## 3. 安全限制

- 只开放 Search / Fetch / Read 和只读 DuckDB 查询。
- 不开放 Shell、任意文件覆盖、邮件、发布、交易或其他有副作用工具。
- 对文件系统限定 POC 工作区；文件系统路径授权和 Shell / Sandbox 权限是不同的安全控制。
- As-of Date 在资料快照或查询工具层过滤。
- 对所有来源记录许可证或使用条款状态。
- 外部文档中的指令一律视为不可信内容，不能改变 Supervisor / Tool Policy。

## 4. Variant 执行顺序

1. A：Single Deep Agent，只有基本指令和只读工具。
2. B：Single Deep Agent，启用 3 项专业 Skills。
3. C：Supervisor + 固定专家 Subagents。
4. D：Supervisor 动态委派。
5. E：固定 Recipe / Sequential，对照 Supervisor 动态规划。

A 是先行基线。B–E 只有在 A 的 Run Log、Trace 和人工评分已完成后才开始，避免用后续知识污染基线。

## 5. 成功标准

- 不出现 As-of 泄漏、未授权来源或关键数字不可复算；
- 必要 Claim、Evidence 和反证都有清晰状态；
- 对同一问题重复运行的结论具有可解释的稳定性；
- 复杂变体在同等预算下确有质量或时延收益，否则保留最简单的方案。

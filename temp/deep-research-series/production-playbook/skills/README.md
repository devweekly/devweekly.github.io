# Deep Agents 金融研究 Skills（首期业务流程 草案）

本目录提供三项第一轮金融研究 Skills，可直接作为 Deep Agents Skill Sources 的文档材料。它们只包含研究指令和输出约定，不包含业务脚本，也不实现 Tool。

## Skills

1. [filings-research](./filings-research/SKILL.md)：查找、阅读和整理公司财报、公告与管理层披露。
2. [financial-metrics-review](./financial-metrics-review/SKILL.md)：通过只读金融数据工具核对指标、期间、单位和计算口径。
3. [evidence-and-contradiction-review](./evidence-and-contradiction-review/SKILL.md)：检查 Claims 与原始 Evidence 的支持关系、冲突和未解决问题。

## 使用原则

- Skill 负责说明“如何研究”；Tool / MCP 负责执行真实查询、读取和计算。
- 不要在 Skill 中写入会变化的公司数字或事实。
- 不要让 Skill 代替权限、来源许可或 As-of 检查。
- 不同 Skill 的职责应尽量不重叠。
- 首期业务流程 运行后，根据 Trace 和人工评估删改 Skills，而不是一开始扩展成几十项。
- 初始版本只用于实验；通过实测和审阅后才考虑稳定化。

参考：[Deep Agents Skills 官方文档](https://docs.langchain.com/oss/javascript/deepagents/skills)。

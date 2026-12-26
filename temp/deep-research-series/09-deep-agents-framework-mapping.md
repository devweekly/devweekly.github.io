---
title: "Deep Research 生产落地系列 09：Deep Agents 与业务系统的职责边界"
date: 2026-12-26
description: "把框架负责的任务组织与企业必须自己承担的数据、权限、财务和审批责任分开。"
tags: [Deep Research, Deep Agents, Snowflake, Finance, Architecture]
---

# Deep Agents 与业务系统的职责边界

## 1. Deep Agents 负责组织研究，不负责保证研究正确

LangChain Deep Agents 是本 POC 唯一指定且必须使用的 Agent Runtime，负责 Supervisor、Skills、Subagents、工具调用和上下文管理；不另选 Agent Runtime，也不从零写一套 Agent 循环。Snowflake 是必选数据源。

但框架不会替企业决定哪些来源可以使用，也不会自动证明财务数字、引用或业务结论正确。研究质量取决于原始数据、指标定义、工具检查和人工审阅。

## 2. 框架提供什么，业务系统还必须做什么

| 工作 | 可以利用的现成能力 | 仍需业务系统负责 |
|---|---|---|
| 组织任务 | Deep Agents Supervisor | 用户范围、任务预算、停止条件 |
| 重复操作说明 | Deep Agents Skills | 维护方法、指标口径和业务负责人 |
| 独立子任务 | Deep Agents Subagents | 决定是否值得委派、检查输出和冲突 |
| 工具调用 | Deep Agents 原生 Tool；MCP 可选 | Snowflake 最小权限、ACL、许可、As-of 和只读限制 |
| 运行状态 | Deep Agents Runtime 自身提供的运行能力 | 业务 Run Manifest、报告版本和恢复政策；底层 LangGraph 不作为独立选型 |
| 运行观察 | 现有应用日志；LangSmith 可选 | 原始来源档案、数字复核和业务验收 |
| 文件与数据访问 | Deep Agents Tool + Snowflake 连接 | Snowflake 数据授权、来源版本、As-of 和查询边界；S3 / DuckDB / Parquet 可选 |
| 结构化结果 | 模型结构化输出和工具 Schema | 数据类型、单位、公式、外键和业务规则校验 |
| 人工介入 | Interrupt / 审批集成 | 谁能批准、批准什么、如何留档和撤回 |

不要把框架接口存在，误解为业务能力已经完成。例如可以调用 Snowflake，不代表公司指标已经正确建模；可以保存运行状态，也不代表正式报告和证据已经归档。

## 3. 三个容易混淆的边界

### Checkpoint 不等于业务档案

Checkpoint 用来继续一次被中断的运行。正式来源、财务事实、Evidence、Claim、报告和审批记录必须另外保存，并且有稳定 ID 和版本。

### Trace 不等于 Evidence

Trace 显示模型和工具做过什么。Evidence 说明某个报告结论由哪一份原始文件、哪个版本、哪个段落支持。Trace 中出现了某个 URL，不代表引用有效。

### Skill 和框架文件权限都不等于企业数据权限

Skill 可以告诉 Agent 只使用 SEC 和公司 IR。Deep Agents 也提供虚拟文件系统的路径读写规则，但这些规则只约束框架自己的文件工具，不能自动约束 Snowflake 查询、第三方 API 或外部沙箱。真正阻止未授权读取的必须是 Snowflake 授权对象、最小权限连接身份和 Tool 执行边界；不能依靠 Prompt 或 Agent 内部文件权限替代。

参考：[Deep Agents Overview：Filesystem permissions](https://docs.langchain.com/oss/javascript/deepagents/overview)。

## 4. 当前选型和部署责任

POC 固定两项技术：
- **LangChain Deep Agents：必选 Agent Runtime。**
- **Snowflake：必选结构化数据源。**
- **Snowflake Tool：必需的薄应用适配，直接注册到 Deep Agents；不要求 MCP 或独立数据服务。**
- 兼容模型：运行时需要，供应商可替换。

以下均为可选组件：独立 LangGraph 编排、LangSmith、S3、DuckDB、Parquet、MCP、独立查询 API、向量检索、调度服务和额外存储。

托管运行和自托管是部署选择，不改变以上业务责任。选择之前必须检查数据处理条款、部署区域、内部网络连接、工具访问方式和运维责任。具体决策见 [ADR-001](./decisions/ADR-001-deep-agents-as-primary-harness.md)。

## 5. 什么时候才写定制代码

按以下顺序解决问题：

1. 先检查业务步骤和报告要求是否写清楚；
2. 再修改 Skill、Recipe 或 Supervisor 指令；
3. 如果缺少数据操作，先在 Deep Agents 内增加一个边界明确的只读 Tool；只有跨进程或复用需求成立时才增加 MCP；
4. 如果 Deep Agents 自身无法满足固定审批顺序、失败分支或恢复路径，再补充少量 LangGraph 编排；
5. 只有反复遇到同一类缺口且影响质量、成本或时效时，才考虑独立服务。

每个定制组件都必须有业务负责人、输入输出、权限范围、失败处理和运营成本。没有这些信息，不应仅为了“架构完整”而添加组件。

## 6. 版本升级和回归

框架、模型和工具升级可能改变工具调用、结构化输出或恢复行为。每次升级至少检查：
- Supervisor 是否仍按原有范围执行；
- Skills 是否能正确读取；
- 工具参数和返回字段是否兼容；
- Checkpoint 恢复是否仍然有效；
- 数据权限和 As-of 检查没有被绕过；
- 同一组验证用例的报告结果没有引入 Critical 错误。

版本号、配置和回归结果写入运行记录。没有通过关键验证，不升级正式使用环境。

参考：
- [Deep Agents Overview](https://docs.langchain.com/oss/javascript/deepagents/overview)
- [Deep Agents Skills](https://docs.langchain.com/oss/javascript/deepagents/skills)
- [LangGraph Checkpointers](https://docs.langchain.com/oss/javascript/langgraph/checkpointers)
- [LangSmith Tracing](https://docs.smith.langchain.com/observability)

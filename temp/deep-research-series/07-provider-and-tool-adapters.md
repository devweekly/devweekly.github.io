---
title: "Deep Research 生产落地系列 07：模型与工具接入策略"
date: 2026-12-26
description: "说明如何通过 Deep Agents、LangChain 和 MCP 接入模型、SEC、公司 IR、文件存储与财务计算工具。"
tags: [Deep Research, Deep Agents, LangChain, MCP, Integration]
---

# 模型与工具接入策略

## 1. 先确定 Agent 框架，再接入模型和数据源

本系列采用 LangChain Deep Agents 作为主要 Agent Harness。模型供应商提供模型能力，数据工具提供真实业务数据，Deep Agents 负责组织步骤和结果整合。

不要让每一家模型供应商变成一套不同的业务工作流。

## 2. 技术分工

| 组件 | 负责内容 | 不负责什么 |
|---|---|---|
| Deep Agents | Supervisor、Skills、Subagents、工具调用和上下文 | 财务数据权威性和访问授权 |
| LangChain Model Integrations | 调用不同模型，统一基础接口 | 业务流程本身 |
| LangChain Tools | 定义具体工具输入输出 | 绕过数据层权限 |
| MCP | 连接外部数据服务和工具 | 自动保证来源许可 |
| LangGraph | 运行状态、Checkpoint、Interrupt 和恢复 | 原始文件和正式报告存储 |
| LangSmith | 运行追踪、费用、错误分析 | 金融事实核验 |
| S3 | 原始资料、数据快照和交付文件 | 多任务并发状态管理 |
| DuckDB | 只读 SQL 和确定性计算 | 管理层定性判断 |

## 3. 首批需要接入的工具

### 来源检索

- SEC / EDGAR 搜索；
- 公司 Investor Relations 页面；
- Earnings Release 和 SEC Filing 下载；
- 官方电话会材料和可授权的 Transcript。

工具输出至少包含 URL、文件标题、发布日期、报告期和原文位置。

### 文件读取

支持 PDF、HTML、XBRL 和结构化表格。读取结果应保留页码、表格或段落位置，避免只返回没有上下文的文本块。

### 财务数据查询

DuckDB / Parquet 提供只读查询：
- 公司与分部指标；
- 报告期间；
- 单位、币种和会计口径；
- 同比、环比、利润率和累计值拆分。

所有写入和数据更新都由受控 Ingestion 流程执行，不允许 Agent 任意修改底层数据文件。

### Evidence Lookup

根据 Evidence ID 返回：
- 原始来源；
- 原文位置；
- 报告期；
- 发布日期；
- 内容版本；
- 与之关联的 Claim 或 Metric。

## 4. 生产工具必须具备的限制

- 服务端验证用户和团队身份；
- 对来源域名、文件目录和数据集执行 allowlist；
- As-of 在检索或数据查询层执行；
- 默认只读；
- 设置超时、调用次数和返回内容上限；
- 记录调用用户、来源、耗时、结果状态和费用；
- 不在日志中写入密钥和不必要的敏感数据；
- 外部文档内容视为不可信输入，不能覆盖系统指令。

## 5. 模型选择原则

首期固定一个主要模型和一套参数，避免把模型、工具和工作流同时变化而无法定位问题。

后续比较模型时重点看：
- 财报表格和长文件读取质量；
- 工具调用成功率；
- 结构化输出稳定性；
- 引用和来源定位准确性；
- 单份报告成本；
- 交付时间；
- 对业务人员的修改量。

不要只按公开模型榜单选择模型，也不要因为某个模型支持更多 Agent 功能就默认迁移整个系统。

## 6. 为什么首期不开发 Provider Adapter 平台

LangChain 已提供模型和工具接入抽象，Deep Agents 已提供任务组织能力。首期只需固定一套可运行配置，并把模型版本和工具配置记入运行记录。

当企业确实需要多个模型供应商、不同数据区域或不同部署方案时，再评估统一配置和路由层。不要预先建设一套新的 Adapter Framework。

## 7. 生产部署前必须验证

- 模型服务是否满足企业数据处理要求；
- 资料是否允许传送给该模型供应商；
- 数据工具是否执行用户权限；
- 工具结果是否能保留原始来源位置；
- As-of 是否在数据层强制执行；
- 失败和超时能否恢复；
- 成本是否能按团队和任务统计。

参考：
- [Deep Agents Overview](https://docs.langchain.com/oss/javascript/deepagents/overview)
- [LangChain Models](https://docs.langchain.com/oss/javascript/langchain/models)
- [LangChain Tools](https://docs.langchain.com/oss/javascript/langchain/tools)
- [MCP](https://modelcontextprotocol.io/introduction)

---
title: "ADR-003：Snowflake 数据源与 Deep Agents Runtime 是 POC 的两项必选技术"
date: 2026-12-26
status: Accepted
---

# ADR-003：Snowflake 数据源与 Deep Agents Runtime 是 POC 的两项必选技术

## 状态

Accepted。适用于金融 Research Workbench 的 POC 基线。后续如需改变这两项硬约束，必须提交新的 ADR，不能在实施文档中默默替换。

## 背景

此前架构把 S3、DuckDB、Parquet、LangSmith、MCP 和 LangGraph 等多个组件写成首期默认技术栈，容易让 POC 变成先搭数据平台和 Agent 基础设施，再验证业务价值。

当前需要先验证的是一条尽可能短的业务链：从指定的财务数据源取到可信数据，由指定 Agent Runtime 完成研究任务，并产出可复核的结果。

## 决策

POC 只有两项固定技术选择：

1. **Snowflake 是必选数据源。** POC 的结构化财务数据必须从 Snowflake 读取。实际数据库、Schema、表和视图名称以现有 Snowflake 环境为准，不在设计文档中虚构物理表。
2. **LangChain Deep Agents 是必选 Agent Runtime。** Supervisor、Skills、工具调用和研究任务执行都运行在 Deep Agents 上；不另选其他 Agent Runtime，也不从零实现 Agent Loop。
3. 使用一个最小的 Snowflake 查询 Tool 连接两者。该 Tool 作为 Deep Agents 应用内的函数即可，不要求单独部署 MCP Server 或 Financial Data Query 微服务。
4. Tool 只接受业务参数（主体、指标、期间、As-of 等），内部执行固定的参数化查询或访问批准的 View。模型不能接收 Snowflake 凭据，也不能提交任意 SQL、表名或列名。
5. 运行时需要一个 Deep Agents 兼容模型，但模型供应商、模型托管方式和具体连接器均可替换，不作额外厂商绑定。

## 最小端到端结构

```text
用户请求
   |
   v
Deep Agents（必选 Agent Runtime）
   |
   v
financial_data_query Tool（应用内薄适配）
   |
   v
Snowflake（必选结构化数据源）
   |
   v
FinancialFact / Metric / Source Lineage
   |
   v
Deep Agents 整理分析与反向证据
   |
   v
Markdown / JSON 研究结果
```

最小 POC 不要求部署独立 Agent Server、MCP Server、数据服务或对象存储。若现有平台已经提供这些能力，可以复用；否则先不增加。

## 必须保证的业务控制

“其他技术可选”不等于安全和研究质量要求可选。无论是否引入额外组件，都必须满足：

- Snowflake 连接使用最小权限身份，只能读取 POC 所需的批准对象；
- Tool 从可信运行上下文取得授权信息，不接受 Agent 自报身份；
- 查询固定参数化，不允许任意 SQL；
- As-of、主体、指标、期间、来源策略和数据版本过滤必须生效；
- 财务事实保留单位、币种、期间、定义版本和来源定位；
- 关键计算可复算，Claim 能回溯到 Fact / Source；
- 凭据不得进入 Prompt、模型上下文或普通日志；
- 重要报告由业务人员审核。

Snowflake Row Access Policy 可以在 Edition 和治理配置支持时作为额外行级控制，但不是 POC 的必选条件；基础安全边界仍由最小权限角色、授权对象 / View 和受控 Tool 共同组成。参考 [Snowflake Row Access Policies 官方文档](https://docs.snowflake.com/en/user-guide/security-row-intro)。

## 明确可选的组件

| 组件 | 采用条件 |
|---|---|
| S3 / 其他对象存储 | 需要归档大量原始 PDF、网页快照、解析工件或正式报告版本时 |
| DuckDB | 有本地分析、离线处理或 Snowflake 不适合承担的辅助分析任务时 |
| Parquet | 有外部文件交换、批量导入导出或列式文件处理需求时 |
| MCP Server | 工具需要跨应用、跨进程或跨团队复用时 |
| 独立 Financial Data Query 服务 | 需要独立部署、横向扩展或集中治理时 |
| LangSmith | 需要更深入的 Trace、调试、成本归因或团队协作时 |
| 独立 LangGraph 编排 | Deep Agents 的标准执行方式无法满足一个已验证的流程缺口时 |
| BM25 / Embedding / 向量数据库 | 关键词检索无法达到所需召回效果时 |
| Scheduler / Event Store / 独立 Checkpointer | 出现明确的调度、恢复或持久化缺口时 |
| 其他外部数据源 | Snowflake 现有数据覆盖不足，且业务和许可评估通过时 |

这些组件可以作为替换或补充适配器，但不能被反向写成 POC 启动的先决条件。DuckDB 不替代 Snowflake 作为本 POC 的必选数据源。

## 影响

- 先完成 Snowflake 数据接入和 Deep Agents 端到端流程，减少非业务基础设施工作；
- 物理 Schema、Snowflake 连接方式和部署身份可以按现有环境配置，不需要先搭建数据湖；
- 可观察性、文件存储、检索和工具协议不会造成供应商锁定；
- 当前 POC 的主要依赖和风险集中在 Snowflake 数据质量 / 授权，以及 Deep Agents 对真实业务任务的执行效果。

## 重新评估条件

只有出现可复现的性能、成本、数据格式、治理或部署问题，并能说明 Snowflake + Deep Agents 的最小结构无法合理解决时，才增加可选组件。若要把 Snowflake 或 Deep Agents 从必选项中移除，必须另行修改本 ADR 并重新验证端到端方案。

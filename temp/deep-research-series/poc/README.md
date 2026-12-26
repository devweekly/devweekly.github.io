# Snowflake + Deep Agents POC：集成设计与契约测试

本目录当前提供 Financial Data Query 的契约、确定性单元测试和端到端集成路径设计。当前尚不是已经连接 Snowflake 并启动 Deep Agents 的完整运行样例。**完整 POC 的固定架构只有 Snowflake 数据源和 Deep Agents Runtime**：Snowflake 提供结构化财务数据，Deep Agents 负责研究执行。当前 16 项测试使用合成夹具，不连接真实 Snowflake，也没有启动 Deep Agents；它们只验证查询参数、授权上下文和期间计算规则。

统一数据对象定义见 [data-contract.schema.json](./data-contract.schema.json)，查询工具 Schema 通过 Schema 引用语法关联其中的 FinancialDataQuery，避免两处字段定义漂移。POC 代码用显式参数校验演示边界；Snowflake 连接器、Deep Agents Tool 集成和真实身份接入仍待实现。

## 运行

要求 Node.js 20 或更高版本，无第三方依赖：

```sh
node --test temp/deep-research-series/poc/*.test.mjs
```

当前包含 16 项查询与期间规则测试，以及机器可读 Schema 结构检查。财务差分使用 BigInt 定点十进制运算，不把金额转为 JavaScript 二进制浮点数。测试数据是合成夹具，不是公司财务数据。通过只说明样例代码和 Schema 结构符合这些基本规则，不等于生产系统安全认证。

## 当前单元测试覆盖

- 拒绝任意 SQL 和未定义参数字段；
- 拒绝缺失 As-of、无效时间戳和非法期间范围；
- 通过服务端上下文检查主体、指标、来源策略和快照权限；
- 只返回 As-of 前公开且属于固定快照的记录；
- public_available_at 未知时拒绝确定性纳入；
- instant 事实不允许作为 YTD 差分输入；
- YTD 差分按 Decimal 字符串做精确运算。
- 口径、维度不一致或缺失数值时拒绝差分。

## POC 必须完成的集成路径

1. **Deep Agents Runtime**：用 Deep Agents SDK 创建真实 Agent；不另选 Agent Runtime。
2. **Snowflake 数据源**：配置最小权限只读连接，确认数据库、Schema、批准 View 和数据版本。
3. **Snowflake Tool**：在 Deep Agents 中注册 `financial_data_query` Tool，只接收 Schema 定义的业务参数，并执行固定参数化查询；不暴露任意 SQL。MCP 和独立查询微服务不是必需条件。
4. **安全与时间语义**：从可信运行上下文取得身份 / 角色范围；查询强制执行 `as_of_instant`、来源策略、期间和主体过滤。Snowflake RBAC / 授权 View 为基础；Row Access Policy 可按 Edition 与治理需要选用。
5. **端到端验收**：由真实 Snowflake 返回数据，经 Deep Agents 完成一条 Earnings Review 或 Peer Comparison 流程，并检查 Fact / Evidence / Metric Trace 回链。

## 可选组件（不作为 POC 启动条件）

- S3 或其他对象存储：大文件、网页快照、报告版本归档；
- DuckDB / Parquet：本地分析、额外数据格式或缓存；
- MCP / 独立 Financial Data Query 服务：跨进程、跨团队复用工具时再采用；
- LangSmith：更细粒度的 Trace、调试和成本归因；
- BM25 / Embedding / 向量数据库：关键词检索无法满足召回需求时再采用；
- 独立 LangGraph 工作流、Scheduler、Event Store：Deep Agents 自身能力不够且有真实场景时再评估。

一个兼容的模型服务是 Agent 执行时的运行配置，但模型供应商不固定，也不构成额外的数据平台选型。

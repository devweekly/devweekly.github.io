# 最小可运行 POC

本目录提供一个不依赖外部服务的确定性测试样例，用来验证 Financial Data Query 的参数边界、As-of 过滤、服务端授权范围、固定快照和基本财务期间规则。

统一数据对象定义见 [data-contract.schema.json](./data-contract.schema.json)，查询工具 Schema 通过 Schema 引用语法关联其中的 FinancialDataQuery，避免两处字段定义漂移。POC 代码用显式参数校验演示运行时边界；它尚未接入通用 JSON Schema validator、DuckDB 或真实身份系统。

## 运行

要求 Node.js 20 或更高版本，无第三方依赖：

```sh
node --test temp/deep-research-series/poc/*.test.mjs
```

当前包含 16 项查询与期间规则测试，以及机器可读 Schema 结构检查。财务差分使用 BigInt 定点十进制运算，不把金额转为 JavaScript 二进制浮点数。测试数据是合成夹具，不是公司财务数据。通过只说明样例代码和 Schema 结构符合这些基本规则，不等于生产系统安全认证。

## 当前覆盖

- 拒绝任意 SQL 和未定义参数字段；
- 拒绝缺失 As-of、无效时间戳和非法期间范围；
- 通过服务端上下文检查主体、指标、来源策略和快照权限；
- 只返回 As-of 前公开且属于固定快照的记录；
- public_available_at 未知时拒绝确定性纳入；
- instant 事实不允许作为 YTD 差分输入；\n- YTD 差分按 Decimal 字符串做精确运算。
- 口径、维度不一致或缺失数值时拒绝差分。

## 生产接入前仍需完成

1. 使用可信认证会话生成授权上下文，不接受 Agent 自报身份；
2. 使用 JSON Schema validator 校验 Tool 输入 / 输出，并将 Financial Data Query 映射到固定 DuckDB 参数化 SQL 或物化快照；
3. 在服务端执行来源 allowlist、ACL、As-of、版本和数据集过滤；
4. 增加 DuckDB 集成测试、并发测试、权限负面测试和完整 report-validation-cases 用例；
5. 对接 Deep Agents Tool，记录 data_snapshot_id、LangSmith Trace、审计日志和 Run 状态。

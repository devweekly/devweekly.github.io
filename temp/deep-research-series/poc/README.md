# 最小可运行 POC

本目录提供一个不依赖外部服务的确定性测试样例，用来验证 Financial Data Query 的输入边界、As-of 过滤、授权范围、固定快照和基本财务期间规则。它不是 DuckDB 生产适配器，也不代表已经接入 Deep Agents、LangSmith 或真实 SEC 数据。

## 运行

要求 Node.js 20 或更高版本，无第三方依赖：

```sh
node --test temp/deep-research-series/poc/financial-query.test.mjs
```

## 当前覆盖

- 任意 SQL、缺失 As-of、无效时间戳拒绝；
- ACL 在服务端参数校验中执行；
- 只返回 As-of 前公开且属于固定快照的记录；
- public_available_at 未知时拒绝确定性纳入；
- instant 事实不允许作为 YTD 差分输入；
- 缺失值不转换为零；
- 查询结果保留 Fact ID 和快照 ID。

测试数据是合成夹具，不是公司财务数据。通过只说明这些确定性规则在样例代码中成立，不等于生产系统安全认证。

## 生产接入前仍需完成

1. 将示例策略替换为从认证会话读取的身份和权限；
2. 将固定查询映射到 DuckDB 参数化 SQL / 预物化快照；
3. 在服务端执行 source allowlist、ACL、As-of 和版本过滤；
4. 增加数据库集成测试、并发测试和真实权限负面测试；
5. 对接 Deep Agents Tool Schema，并记录 data_snapshot_id、Trace 和审计日志。

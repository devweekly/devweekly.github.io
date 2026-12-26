# PC-01 运行记录

## 任务信息

- Run ID：RUN-PC-01-2026-12-26-MANUAL
- 类型：Peer Comparison
- 主体：Microsoft、Amazon、Alphabet
- 报告期：各家公司截至 2025-09-30 的季度
- As-of：2025-11-01T23:59:59-04:00
- 报告工件：[PC-01 Cloud Hyperscalers Q3 2025](../reports/PC-01-cloud-hyperscalers-q3-2025.md)
- 研究资料重新读取时间：2026-12-26T04:03:26Z

## 本次执行方式

- 执行类型：人工按 Recipe 进行的来源核验与计算复核。
- Deep Agents SDK / LangGraph / LangSmith：未运行。
- SEC / IR 工具：通过公开网页资料核对，不是项目内部 MCP 工具。
- DuckDB / Parquet：未建立财务数据集或快照。
- S3：未写入生产资料桶。
- 计算：按原始财报值独立复算；没有通过正式 SQL 查询服务。

本记录不是 Deep Agents 应用运行成功的证明。

## 来源清单和 As-of

| Source ID | 文件 | SEC 公开信息 |
|---|---|---|
| S1 / S2 | Microsoft FY2026 Q1 Release / 10-Q | 2025-10-29；10-Q Accepted 16:10:48 |
| S3 / S4 | Amazon Q3 Release / 10-Q | Release 2025-10-30；10-Q Accepted 2025-10-30 18:18:21，Filing Date 10-31 |
| S5 / S6 | Alphabet Q3 8-K Exhibit / 10-Q | 8-K 2025-10-29；10-Q Accepted 2025-10-29 21:55:01，Filing Date 10-30 |

六份资料均早于 As-of 2025-11-01。历史纳入依据为原始公开 / Accepted 时间，不是本次重新读取时间。原始字节未归档，SHA-256 未计算，raw_uri 未建立；source_location 使用报告中记录的 SEC 章节 / 表格定位，尚未形成正式数据库记录。

## 交付检查

- [x] 三家公司主体和期间明确
- [x] 三家公司季度期末均为 2025-09-30
- [x] As-of 和时区明确
- [x] 所有来源在截止时间前公开
- [x] 集团财务数字回到原始公告 / 10-Q
- [x] 云分部收入和营业利润回到原始分部披露
- [x] 云分部定义差异已说明
- [x] 三家公司 CapEx 原始口径已保留，不做无条件排名
- [x] Amazon severance / FTC / depreciation estimate 已区分
- [x] Alphabet EC fine 已归入正确的费用范围
- [x] RPO / Backlog / AWS 长期合同承诺未强行比较
- [ ] 三家公司分析师逐项签核
- [ ] 业务负责人批准
- [ ] 正式工具链运行、数据快照和权限检查

## 质量与业务收益

- 关键数字：已进行来源复核和独立计算；正式抽查表待分析师填写。
- Critical Claim：待分析师指定并签核。
- 分析师主动工作时间：未测量。
- 系统等待时间：不适用，本次未运行应用系统。
- 模型 / 工具 / 数据许可成本：未测量。
- LangSmith Trace URL：无。
- DuckDB / S3 快照：无。

## 结果

- 运行状态：COMPLETED（本次人工来源核验工作已完成）。
- 执行分类：MANUAL_SOURCE_VERIFIED。
- 报告状态：DRAFT（待分析师审核）。
- 验收结果：BLOCKED，正式应用运行和业务签核尚未完成。
- 生产验收结果：BLOCKED，待实际应用运行和业务签核。
- 未解决事项：见报告 U-01 至 U-06。

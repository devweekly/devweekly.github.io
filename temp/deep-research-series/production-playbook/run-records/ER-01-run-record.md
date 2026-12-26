# ER-01 运行记录

## 任务信息

- Run ID：RUN-ER-01-2026-12-26-MANUAL
- 类型：Earnings Review
- 主体：Microsoft Corporation（CIK 0000789019）
- 报告期：FY2026 Q1，截至 2025-09-30
- As-of：2025-11-01T23:59:59-04:00
- 报告工件：[ER-01 Microsoft FY2026 Q1](../reports/ER-01-microsoft-fy2026-q1.md)
- 研究资料重新读取时间：2026-12-26T04:03:26Z

## 本次执行方式

- 执行类型：人工按 Recipe 进行的来源核验与计算复核。
- Deep Agents SDK：未运行。
- LangGraph Checkpoint：未生成。
- LangSmith Trace：未生成。
- SEC / IR 工具：通过公开网页资料核对，不是项目内部 MCP 工具。
- DuckDB / Parquet：未建立数据集或快照。
- S3：未写入生产资料桶。
- 正式报告 Schema：按仓库的 Markdown 报告模板手工填写。

因此，本记录不能作为应用系统实际运行成功的证据。

## 来源清单

| Source ID | 首次公开 / SEC 接收日期 | 内容 |
|---|---|---|
| S1 | 2025-10-29 | Microsoft FY2026 Q1 Earnings Release |
| S2 | 2025-10-29，SEC Accepted 16:10:48 | Microsoft Form 10-Q，Accession 0001193125-25-256321 |

两个来源均早于 As-of。检索时重新读取了官方页面；原始公开日期与本次重新读取时间分开保存。原始字节未归档，SHA-256 未计算，raw_uri 未建立；source_location 使用报告中记录的 SEC 章节 / 表格定位，尚未形成正式数据库记录。

## 交付检查

- [x] 公司主体和财季明确
- [x] As-of 截止时间和时区明确
- [x] 使用范围内的官方来源
- [x] 公司报告期、公开时间和文件版本已登记
- [x] 关键集团财务数字回到 10-Q 核对
- [x] Intelligent Cloud 分部数字回到 10-Q 核对
- [x] 关键比率独立复算
- [x] RPO、Microsoft Cloud 和 Azure 指标没有混用
- [x] 成本上升和基础设施影响已纳入
- [ ] 分析师逐项签核
- [ ] 业务负责人批准
- [ ] 正式工具链执行及运行快照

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
- 未解决事项：见报告 U-01 至 U-05。

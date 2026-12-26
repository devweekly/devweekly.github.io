---
title: "2025 Q3 首批报告来源与字段摄取映射"
date: 2026-12-26
description: "将 ER-01 / PC-01 的六份官方来源映射到 Source Location、Financial Fact 和 Metric Trace。"
tags: [Finance, Data Ingestion, Source Mapping]
---

# 2025 Q3 首批报告来源与字段摄取映射

> **状态：MAPPING_READY_NOT_INGESTED。** 本文是人工核验后的摄取字段映射，不是已运行的 ETL。原始文件归档、SHA-256、许可审批、Snowflake 字段映射、数据源接入和数据版本标识仍未完成；原始文件归档与 SHA-256 属于可选归档能力。

## 1. 范围

- 历史截止：`2025-11-01T23:59:59-04:00`（America/New_York）。
- 期间：2025-07-01 至 2025-09-30；Microsoft 财季标签为 FY2026 Q1。
- 来源：S1–S6；机器可读种子：[q3-2025-source-fact-map.json](./fixtures/q3-2025-source-fact-map.json)。
- 数据链：Source Document → Source Location → Financial Fact / Company KPI → Metric Trace → Evidence / Claim。
- S1–S6、L-*、F-*、MT-* 都是当前人工登记编号，不是数据库生成的正式主键。

## 2. 来源清单

| ID | 来源文件 | 首次公开 / 监管接收记录 | 主要用途 |
|---|---|---|---|
| S1 | Microsoft FY2026 Q1 Earnings Release | 2025-10-29（页面日期） | Microsoft Cloud、Azure 增长、Commercial RPO 交叉核对 |
| S2 | Microsoft Form 10-Q，0001193125-25-256321 | 2025-10-29；Accepted 16:10:48 | 合并财务、Intelligent Cloud、PPE、折旧、RPO |
| S3 | Amazon Q3 2025 Earnings Release | 2025-10-30（页面日期） | Q3 业绩摘要交叉核对 |
| S4 | Amazon Form 10-Q，0001018724-25-000123 | 2025-10-30；Accepted 18:18:21 | 合并财务、AWS、Cash CapEx、合同承诺、特殊费用 |
| S5 | Alphabet Q3 2025 Earnings Release（8-K Exhibit） | 2025-10-29；8-K Received 16:02:10 | 集团数据、单季度 PPE、Google Cloud backlog |
| S6 | Alphabet Form 10-Q，0001652044-25-000091 | 2025-10-29；Accepted 21:55:01 | 集团财务、Google Cloud 分部、EC fine、九个月累计交叉核对 |

来源原始 URL 和 accession 见[来源登记表](./source-register.md)。上述 SEC 时间先保留来源原始显示值；正式入库前必须确认时区和公开可访问时间。SEC Accepted / Received 不能未经来源策略确认就自动等同于 public_available_at。

## 3. 定位规则

HTML / SEC 文件不能仅依赖浏览器显示行号。正式 Source Location 至少保留：
- source_document_id + source_version；
- Part / Item / Note / MD&A 章节；
- 表格标题、行标签、列标签和列期间；
- 原始单位、符号及 XBRL dimensions（若有）；
- XBRL fact_tag / context_id（若可以从原始 XBRL 实例绑定）。

JSON 样例中的 `observed_html_lines` 仅用于本轮人工复核跳转，不是稳定定位主键。PDF 页码要注明 PDF 页码或印刷页码；HTML 不得虚构页码。

## 4. Microsoft（S1 / S2）

| 字段 / metric_id | 原文定位 | 2025 Q3 / FY2026 Q1 | 上年同期 | 口径 |
|---|---|---:|---:|---|
| revenue_consolidated | S2，Note 16 Segment Information，Total 行；Consolidated Statements of Income 交叉核对 | 77,673 USDm | 65,585 USDm | GAAP 合并收入 |
| operating_income_consolidated | S2，Note 16，Total → Operating income | 37,961 USDm | 30,552 USDm | GAAP 合并营业利润 |
| segment_revenue_reported（Intelligent Cloud） | S2，Note 16，Intelligent Cloud → Revenue | 30,897 USDm | 24,092 USDm | 公司报告分部 |
| segment_operating_income_reported（Intelligent Cloud） | S2，Note 16，Intelligent Cloud → Operating income | 13,391 USDm | 10,503 USDm | 公司报告分部 |
| cash_ppe_purchases | S2，Cash Flows Statements，Additions to property and equipment | 19,394 USDm | 14,923 USDm | 现金流出原始符号需保留；展示时可转成正支出 |
| depreciation_and_amortization | S2，Note 6，Property and Equipment | 约 7.1 USD bn | 约 4.7 USD bn | 原文只精确到 0.1B，不得补造精度 |
| microsoft_cloud_revenue | S1 / S2，FY2026 Q1 highlights / MD&A | 49.1 USD bn | — | 公司自定义 KPI，不等于 Intelligent Cloud |
| microsoft_cloud_revenue_growth_yoy | S1 / S2，FY2026 Q1 highlights | +26% | — | 公司披露增长率 |
| azure_other_cloud_growth_yoy | S1 / S2，FY2026 Q1 highlights | +40% | — | 只披露增长率，不是 Azure 绝对收入 |
| microsoft_commercial_rpo | S2，Note 11 Revenue / RPO | 392 USD bn | — | 2025-09-30 instant 余额；total RPO 为 398B |

**关键边界：** Microsoft Cloud 49.1B、Azure and other cloud services +40%、Intelligent Cloud 30.897B 是三个不同口径。必须用不同 metric_id，不能按名称中出现 cloud 就合并。

## 5. Amazon（S3 / S4）

| 字段 / metric_id | 原文定位 | 2025 Q3 | 上年同期 | 口径 |
|---|---|---:|---:|---|
| revenue_consolidated | S4，Consolidated Statements of Operations，Net sales | 180,169 USDm | 158,877 USDm | GAAP 合并净销售额 |
| operating_income_consolidated | S4，同表，Operating income | 17,422 USDm | 17,411 USDm | GAAP 合并营业利润 |
| aws_revenue | S4，Note 8 Segment Information，AWS → Net sales | 33,006 USDm | 27,452 USDm | AWS 报告分部 |
| segment_operating_income_reported（AWS） | S4，MD&A，Operating income by segment → AWS | 11,434 USDm | 10,447 USDm | AWS 报告分部营业利润 |
| company_management_capex | S4，MD&A / Liquidity and Capital Resources，Cash capital expenditures | 34.2 USD bn | 21.3 USD bn | 公司现金 CapEx 定义，不等于 PPE purchases |
| aws_long_term_service_commitments | S4，Unearned Revenue，原始合同期限超过一年部分 | 约 200 USD bn | — | 2025-09-30 instant；加权平均剩余期限 3.8 年，收入主要由客户实际使用驱动 |
| useful_life_estimate_change_depreciation_effect | S4，Property and Equipment / useful-life estimate | 392 USDm | — | 部分服务器及网络设备寿命由六年改五年导致 Q3 D&A 增加 |
| ftc_settlement_expense / estimated_severance_expense | S4，MD&A / Operating Income | 约 2.5B / 约 1.8B | — | 特殊费用；分别保存来源、分部归属和约数精度 |

Amazon Q3 GAAP 营业利润必须保留 17.422B。将 FTC settlement 与 severance 费用机械加回得到的金额，不是 10-Q 单独披露的正式 Non-GAAP 营业利润。

## 6. Alphabet（S5 / S6）

| 字段 / metric_id | 原文定位 | 2025 Q3 | 上年同期 | 口径 |
|---|---|---:|---:|---|
| revenue_consolidated | S6，Consolidated Statements of Income，Revenues | 102,346 USDm | 88,268 USDm | GAAP 合并收入 |
| operating_income_consolidated | S6，同表，Income from operations | 31,228 USDm | 28,521 USDm | GAAP 合并营业利润 |
| google_cloud_revenue | S6，Note 15 Segment Information，Google Cloud | 15,157 USDm | 11,353 USDm | 报告分部收入 |
| segment_operating_income_reported（Google Cloud） | S6，Note 15，Google Cloud → Operating income | 3,594 USDm | 1,947 USDm | 报告分部营业利润 |
| cash_ppe_purchases | **S5，8-K Exhibit，季度现金流量表 / FCF reconciliation** | 23,953 USDm | 17,197 USDm | 直接披露的三个月数值，现金流出原始符号需保留 |
| google_cloud_backlog | S5，CEO statement / Q3 highlights | 155 USD bn | — | 2025-09-30 backlog 余额，不能直接等同 Microsoft RPO |
| ec_fine_expense | S6，Note 15 / Segment Expenses | 约 3.5 USD bn | — | 属于 Google Services，不属于 Google Cloud |

**期间边界：** S5 8-K 的季度表直接列示 PPE purchases 23.953B / 17.197B。S6 10-Q 的现金流表列示九个月累计 63.596B / 38.259B。两组数据必须分别保存，不能把 YTD 值误当成三个月，也不需要用 Q2 累计值重算 S5 已直接披露的季度值。

## 7. 指标计算映射

| 指标 | 公式 | 输入字段 |
|---|---|---|
| revenue_growth_yoy | 本期收入 / 上年同期收入 - 1 | 同一 issuer 的两期 revenue_consolidated Fact |
| segment_operating_margin | 分部营业利润 / 分部收入 | 同一 segment、同一期间的两个 Fact |
| capex_growth_same_company_basis | 本期支出 / 上年同期支出 - 1 | 同一 issuer、同一来源定义和期间语义的两期 CapEx / PPE Fact |

正式 Metric Trace 必须保存 input_fact_ids、definition_version、公式版本、原始单位、标准化单位、精度、as_of_instant 和 data_snapshot_id。不同公司的现金 CapEx / PPE 定义不能因为都能计算同比而变成同口径跨公司排名。

## 8. 摄取和拒绝规则

1. 先保存来源文件版本，再解析；计算 SHA-256 并写入不可覆盖的原始对象。网页 URL 本身不是不可变文件快照。
2. 保留原始数值、单位和符号；展示层的正负号转换必须留下转换规则。
3. 只有同一主体、同一概念、同一财年、同一维度、同单位和同会计口径的 YTD Fact 才允许差分。Instant 余额不得按期间流量差分。
4. 公司 KPI、GAAP 财务报表项、估算值和计算值分层存储，不得相互覆盖。
5. IR 页面只显示日期时保存日期和 `time_precision=date`，不构造午夜 timestamp。SEC 接收时间保留原值并另行完成时区和公开时间确认。
6. 公开可访问不自动等于允许长期复制、存档或对外再分发；存档和输出前完成许可核查。
7. 正式入库后由数据层生成 ID；本映射的人工编号只用于迁移对照。

## 9. 本轮完成与未完成

- [x] 人工核对 S1–S6 及 ER-01 / PC-01 的主要数字字段。
- [x] 映射主要章节、表格、行、列、单位和期间。
- [x] 区分 Microsoft 公司 KPI 与报告分部、Amazon 现金 CapEx 与 GAAP 利润、Alphabet 季度与 YTD PPE。
- [x] 提供机器可读 JSON 种子样例。
- [ ] 下载并归档六份来源原始版本，生成 SHA-256 和 raw_uri。
- [ ] 归一化 SEC 时间并按来源策略确认 public_available_at。
- [ ] 完成许可审查、Source Location / Financial Fact 正式入库。
- [ ] 创建 data_snapshot_id，生成数据库正式 ID，并由正式业务链重跑两份报告。
- [ ] 完成分析师核对和业务审批。

## 10. 官方来源

- [S1 Microsoft FY2026 Q1 Earnings Release](https://www.microsoft.com/en-us/Investor/earnings/FY-2026-Q1/press-release-webcast)
- [S2 Microsoft FY2026 Q1 Form 10-Q](https://www.sec.gov/Archives/edgar/data/789019/000119312525256321/msft-20250930.htm)
- [S3 Amazon Q3 2025 Earnings Release](https://ir.aboutamazon.com/news-release/news-release-details/2025/Amazon-com-Announces-Third-Quarter-Results/default.aspx)
- [S4 Amazon Q3 2025 Form 10-Q](https://www.sec.gov/Archives/edgar/data/1018724/000101872425000123/amzn-20250930.htm)
- [S5 Alphabet Q3 2025 8-K Exhibit](https://d18rn0p25nwr6d.cloudfront.net/CIK-0001652044/0a2dacfc-84b9-4ca4-b759-7c5ffa143414.html)
- [S6 Alphabet Q3 2025 Form 10-Q](https://www.sec.gov/Archives/edgar/data/1652044/000165204425000091/goog-20250930.htm)

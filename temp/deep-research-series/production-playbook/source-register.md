# 官方来源登记表与使用规则

本表列出首批业务场景的官方来源。使用时必须以文件自身的发布日期和报告期间为准，不能把当前网页上后续更新的内容混入历史 As-of 查询。

## Microsoft Corporation（MSFT）

| 期间 | 财报期标签 | 公告日期 | 官方来源 |
|---|---|---|---|
| 2025-03-31 | FY2025 Q3 | 2025-04-30 | [Earnings Release](https://www.microsoft.com/en-us/investor/earnings/fy-2025-q3/press-release-webcast) |
| 2025-06-30 | FY2025 Q4 | 2025-07-30 | [Earnings Release](https://www.microsoft.com/en-us/Investor/earnings/fy-2025-Q4/press-release-webcast) |
| 2025-09-30 | FY2026 Q1 | 2025-10-29 | [Earnings Release](https://www.microsoft.com/en-us/Investor/earnings/FY-2026-Q1/press-release-webcast) |

财报及公司文件：[Microsoft SEC Filings](https://www.microsoft.com/en-us/Investor/sec-filings.aspx)。Microsoft 的财季与日历季度标签不同，报告时必须同时保留财季名称和期末日。

## Amazon.com, Inc.（AMZN）

| 期间 | 公告日期 | 官方来源 |
|---|---|---|
| 2025 Q1 | 2025-05-01 | [Q1 Results](https://ir.aboutamazon.com/news-release/news-release-details/2025/Amazon-com-Announces-First-Quarter-Results/) |
| 2025 Q2 | 2025-07-31 | [Q2 Results](https://ir.aboutamazon.com/news-release/news-release-details/2025/Amazon-com-Announces-Second-Quarter-Results/) |
| 2025 Q3 | 2025-10-30 | [Q3 Results](https://ir.aboutamazon.com/news-release/news-release-details/2025/Amazon-com-Announces-Third-Quarter-Results/) |

SEC 文件：[Amazon EDGAR Filings](https://www.sec.gov/edgar/browse/?CIK=1018724&owner=exclude)。

## Alphabet Inc.（GOOGL / GOOG）

| 期间 | 公告日期 | 官方来源 |
|---|---|---|
| 2025 Q1 | 2025-04-24 | [Q1 Results](https://abc.xyz/investor/news/news-details/2025/Alphabet-Announces-First-Quarter-2025-Results-04-24-2025/default.aspx) |
| 2025 Q2 | 2025-07-23 | [Q2 Results](https://abc.xyz/investor/news/news-details/2025/Alphabet-Announces-Second-Quarter-2025-Results/default.aspx) |
| 2025 Q3 | 2025-10-29 | [Q3 Results](https://abc.xyz/investor/news/news-details/2025/Alphabet-Announces-Third-Quarter-2025-Results-2025-mIRgD3AI4A/default.aspx) |

SEC 文件：[Alphabet EDGAR Filings](https://www.sec.gov/edgar/browse/?CIK=1652044&owner=exclude)。

## 首批报告使用的实际文件版本

下列 SEC 文件与业绩公告用于 [ER-01](./reports/ER-01-microsoft-fy2026-q1.md) 和 [PC-01](./reports/PC-01-cloud-hyperscalers-q3-2025.md)。SEC Accepted 时间与 Filing Date 分开记录；历史 As-of 采用资料首次公开可获得时间，而不是本次重新读取时间。

| source_document_id | 公司 / 文件 | 首次公开 / Accepted | SEC Filing Date | Accession / 说明 |
|---|---|---|---|---|
| S1 | Microsoft FY2026 Q1 Earnings Release | 2025-10-29（官方页面标注日期） | — | [Microsoft IR](https://www.microsoft.com/en-us/Investor/earnings/FY-2026-Q1/press-release-webcast) |
| S2 | Microsoft Form 10-Q | 2025-10-29 16:10:48 Accepted | 2025-10-29 | 0001193125-25-256321；[SEC Filing](https://www.sec.gov/Archives/edgar/data/789019/000119312525256321/msft-20250930.htm) |
| S3 | Amazon Q3 2025 Earnings Release | 2025-10-30（官方页面标注日期） | — | [Amazon IR](https://ir.aboutamazon.com/news-release/news-release-details/2025/Amazon-com-Announces-Third-Quarter-Results/default.aspx) |
| S4 | Amazon Form 10-Q | 2025-10-30 18:18:21 Accepted | 2025-10-31 | 0001018724-25-000123；[SEC Filing](https://www.sec.gov/Archives/edgar/data/1018724/000101872425000123/amzn-20250930.htm) |
| S5 | Alphabet Q3 2025 Earnings Release（8-K Exhibit） | 2025-10-29 16:02:10（8-K received） | — | [8-K Exhibit](https://d18rn0p25nwr6d.cloudfront.net/CIK-0001652044/0a2dacfc-84b9-4ca4-b759-7c5ffa143414.html) |
| S6 | Alphabet Form 10-Q | 2025-10-29 21:55:01 Accepted | 2025-10-30 | 0001652044-25-000091；[SEC Filing](https://www.sec.gov/Archives/edgar/data/1652044/000165204425000091/goog-20250930.htm) |

**本轮采集限制：** 报告中记录了页面 / Filing 时间和 accession，但本次没有下载并归档原始文件字节，也没有计算 SHA-256。它们不能被误标成已完成 source archive；正式接入时必须补齐 raw_uri、content_sha256、license_status 和精确 Source Location。

## 来源优先级

1. SEC 10-Q / 10-K / XBRL：财务数字、分部披露、现金流和 MD&A；
2. 公司 IR Earnings Release / Financial Statements：季度结果和公司披露指标；
3. 公司官方 Earnings Call / Webcast：管理层需求、产能、订单和资本开支解释；
4. 第三方资料：只能作为查找线索，重大数字和引述必须回到官方原始来源。

## 每份资料必须留存

- 原始 URL；
- 文件标题和类型；
- 发布日期；
- 报告期 / 期末日；
- 保存时间；
- 文件版本或 SHA-256；
- 使用许可状态；
- 是否符合当前任务的 As-of；
- 具体引用位置。

## 使用限制

- 不允许使用未经授权的付费数据库内容；
- 不允许把新闻摘要当作财务数字原始来源；
- 同一公告的多家转载不算多份独立来源；
- 来源无法访问时应记录原因，不能伪装成已检查；
- As-of 之后的资料只能用于新版本任务，不能回填旧版本结果。

## 来源接入时必须补齐的元数据

每个具体文件版本必须登记到 Source Document，而不是只登记一个长期有效的网页 URL：

- source_document_id、issuer_id、document_type、title、canonical_url；
- public_available_at、accepted_at（若有）、retrieved_at；
- period_start / period_end、fiscal_year / fiscal_period；
- source_version / accession number、content_sha256、raw_uri；
- license_status、allowed_use、supersedes_document_id；
- 解析状态和具体 source_location_id。

### 数据来源边界

| 来源类型 | 首期处理 | 进入正式报告的条件 |
|---|---|---|
| SEC / 监管披露 | 核心一手来源 | 保留提交 / 公开时间、原始 Filing、XBRL context 和定位 |
| 公司 IR / Earnings Release | 核心一手来源 | 保存首次公开版本、发布时间和原始链接 |
| 公司官方电话会 / Transcript | 用于管理层表述和指引 | 分别记录事件时间与 Transcript 首次公开时间；核实是否有正式文本及使用条件 |
| 新闻 / 行业资料 | 仅作补充线索，首期不是财务数字权威来源 | 需业务需要、来源许可、发布日期和独立性检查 |
| 分析师预期 / 付费研究 / 专家访谈 | 不默认接入 | 先取得业务负责人批准、合同 / 许可确认、供应商和费用评估，再纳入来源白名单 |

没有得到授权的数据源不进入 Tools / MCP 白名单。AlphaSense 类产品的内容覆盖能力不能被当成可以无条件抓取或复用第三方内容的许可。


## 首批报告的字段摄取映射

- [2025 Q3 首批报告来源与字段摄取映射](./ingestion-mapping-q3-2025.md)
- [机器可读来源 / Fact 映射样例](./fixtures/q3-2025-source-fact-map.json)

以上为人工核验后的映射准备材料；原始文件归档、SHA-256、许可复核和正式入库仍待执行。

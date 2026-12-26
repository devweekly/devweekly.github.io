---
title: "PC-01：Microsoft、Amazon、Alphabet 2025 Q3 云业务同行比较"
date: 2026-12-26
status: Draft for analyst review
tags: [Finance, Peer Comparison, Cloud, AI Infrastructure, Microsoft, Amazon, Alphabet]
---

# PC-01：Microsoft、Amazon、Alphabet 2025 Q3 云业务同行比较

## 报告信息

| 字段 | 内容 |
|---|---|
| report_id / version | PC-01-CLOUD-Q32025 / 1.0 |
| 任务 | 三家公司同行比较 |
| 公司 | Microsoft、Amazon、Alphabet |
| 报告期间 | 截至 2025-09-30 的季度 |
| 各公司财季 | Microsoft FY2026 Q1；Amazon 2025 Q3；Alphabet 2025 Q3 |
| As-of | 2025-11-01 23:59:59 America/New_York |
| 运行编号 | RUN-PC-01-2026-12-26-MANUAL |
| 来源范围 | 三家公司官方 Investor Relations、SEC 10-Q、Alphabet Q3 8-K |
| 数据快照 | 未建立 Snowflake 数据版本 / Snapshot；对象存储归档为可选 |
| 报告状态 | Draft for analyst review |
| 生产链状态 | 尚未通过必选的 Deep Agents + Snowflake POC 运行；待分析师核验和签字 |

> 三家公司本季度期末均为 2025-09-30，比较期间一致。但云业务分部的定义并不一致，尤其 Microsoft 同时披露 Microsoft Cloud 公司 KPI 和更宽的 Intelligent Cloud 报告分部。本报告不把不同口径强行合并或排名。本文 Fact ID、Evidence ID 和 Metric Trace ID 是报告内追溯编号，并非已经入库的业务数据 ID。

## 1. 执行摘要

1. **三家公司集团收入均增长。** Microsoft 收入 776.73 亿美元，同比增长约 18.4%；Alphabet 收入 1,023.46 亿美元，同比增长约 16.0%；Amazon 收入 1,801.69 亿美元，同比增长约 13.4%。公司披露的四舍五入增长率分别为 18%、16% 和 13%。[C-01]
2. **云业务收入增长快于集团收入，但指标范围不同。** Microsoft 披露 Microsoft Cloud 收入 491 亿美元、增长 26%，Azure and other cloud services 增长 40%；AWS 收入 330.06 亿美元、增长约 20.2%；Google Cloud 收入 151.57 亿美元、增长约 33.5%。这些数据可显示各自业务趋势，但不可直接按收入绝对值排名。[C-02]
3. **云分部利润表现分化。** Intelligent Cloud 营业利润增长约 27.5%，AWS 营业利润增长约 9.4%，Google Cloud 营业利润增长约 84.6%。按各自分部收入计算，利润率分别约 43.3%、34.6% 和 23.7%；由于分部边界、成本分摊和会计口径不同，这些利润率只作公司内部趋势观察，不作严格效率排名。[C-03]
4. **基础设施投入继续增加。** Microsoft 固定资产新增约 193.94 亿美元，Amazon 披露现金资本开支 342 亿美元，Alphabet 购买固定资产约 239.53 亿美元。三家公司披露名称和计量范围不完全相同，不能把数字差异直接解释成 AI 投入规模高低。[C-04]
5. **合同储备都提供了需求信号，但不是同一指标。** Microsoft Commercial RPO 为 3,920 亿美元；Amazon 披露 AWS 相关、原始合同期限超过一年的未来服务承诺约 2,000 亿美元；Alphabet Google Cloud backlog 为 1,550 亿美元。三者定义、合同范围和收入确认条件不同，不适合按数值排名。[C-05]

**本期判断：** 三家公司披露均显示云业务增长和数据中心基础设施投入扩大。Microsoft 的 Azure 增长率较高；Google Cloud 的分部利润增长较快；AWS 规模大、收入增长约 20%，但分部利润率下降，并受到折旧估计变化和 severance 成本影响。仅凭这些公司披露，不能得出“行业需求已经超过供给”或“全行业存在统一产能缺口”的结论。

## 2. 比较范围与口径

- 比较期间：各家公司截至 2025-09-30 的三个月；
- As-of：2025-11-01 23:59:59 America/New_York；
- 合并财务数据采用 GAAP 披露；
- 增长率按本季度除以上年同期减一复算，并与公司披露的四舍五入值核对；
- 公司自定义 KPI、分部数据、RPO、Backlog 和现金资本开支单独标识；
- 未经定义核对的指标不做跨公司排名。

## 3. 集团财务表现

金额单位为十亿美元。

| 指标 | Microsoft FY2026 Q1 | Amazon 2025 Q3 | Alphabet 2025 Q3 |
|---|---:|---:|---:|
| 合并收入 | 77.673 | 180.169 | 102.346 |
| 上年同期收入 | 65.585 | 158.877 | 88.268 |
| 收入同比（复算） | +18.4% | +13.4% | +16.0% |
| 公司披露同比（约） | +18% | +13% | +16% |
| GAAP 营业利润 | 37.961 | 17.422 | 31.228 |
| 上年同期营业利润 | 30.552 | 17.411 | 28.521 |
| 营业利润同比（复算） | +24.3% | +0.1% | +9.5% |
| 当前营业利润率（复算） | 48.9% | 9.7% | 30.5% |
| 上年同期营业利润率（复算） | 46.6% | 11.0% | 32.3% |
| 营业利润率变化 | +2.3 个百分点 | -1.3 个百分点 | -1.8 个百分点 |

**解释限制：** Microsoft、Amazon 和 Alphabet 的集团业务组合不同。集团营业利润率不适合拿来评价云分部效率；Amazon 的低集团利润率与其零售、物流和广告等业务结构相关，不能据此推断 AWS 经营效率低。

### Alphabet 欧盟罚款的单独处理

Alphabet Q3 GAAP 营业利润为 312.28 亿美元，其中包含 34.57 亿美元 European Commission（EC）罚款。罚款计入 Google Services 相关费用，不是 Google Cloud 经营成本。

Alphabet 在 8-K 中单独提供了排除 EC fine 的 Non-GAAP 营业利润 346.85 亿美元，较上年同期增长约 21.6%，对应营业利润率约 33.9%。这项调整可帮助解释本季度集团利润变化，但本报告的集团主表仍保留 GAAP 数据；不把调整后数据与其他公司的 GAAP 数字混排。

### Amazon 特殊费用及折旧估计

Amazon Q3 GAAP 营业利润 174.22 亿美元，包含：
- 约 25 亿美元 FTC 诉讼和解费用，计入 Other operating expense，影响 North America；
- 约 18 亿美元估计 severance 成本，主要计入 Technology and infrastructure、Sales and marketing、General and administrative，并影响所有分部。

此外，Amazon 自 2025-01-01 起，将一部分服务器和网络设备的预计使用年限从六年调整为五年。公司披露，这项估计变化使 Q3 折旧和摊销费用增加约 3.92 亿美元、净利润减少约 2.98 亿美元，主要影响 AWS。

因此，AWS 本季度营业利润增长约 9.4%，低于收入增长约 20.2%；不能只凭利润率下降就判断价格竞争或需求放缓，折旧和人员费用变化也必须纳入解释。

## 4. 云业务指标比较

### 4.1 公司披露的云收入和分部利润

金额单位为十亿美元。

| 公司 / 指标 | 本期收入 | 上年同期 | 收入同比 | 本期营业利润 | 上年同期 | 营业利润同比 |
|---|---:|---:|---:|---:|---:|---:|
| Microsoft Intelligent Cloud | 30.897 | 24.092 | +28.2% | 13.391 | 10.503 | +27.5% |
| Amazon AWS | 33.006 | 27.452 | +20.2% | 11.434 | 10.447 | +9.4% |
| Alphabet Google Cloud | 15.157 | 11.353 | +33.5% | 3.594 | 1.947 | +84.6% |

| 公司 / 分部 | 本期营业利润率 | 上年同期营业利润率 | 变化 |
|---|---:|---:|---:|
| Microsoft Intelligent Cloud | 43.3% | 43.6% | -0.25 个百分点 |
| Amazon AWS | 34.6% | 38.1% | -3.41 个百分点 |
| Alphabet Google Cloud | 23.7% | 17.1% | +6.56 个百分点 |

### 4.2 不能混用的 Microsoft 云口径

Microsoft 还披露：
- Microsoft Cloud 收入 491 亿美元，同比增长 26%；
- Azure and other cloud services 收入增长 40%；
- Intelligent Cloud 报告分部收入 308.97 亿美元，同比增长约 28.2%。

这三个数字不是同一口径。Microsoft Cloud 是公司组合 KPI；Azure and other cloud services 是增长指标，未在该公告中提供绝对收入；Intelligent Cloud 是包含服务器产品、云服务和企业服务的报告分部。不能将 491 亿美元或 40% 与 AWS / Google Cloud 分部收入直接比较。

### 4.3 比较状态

| 比较项目 | 状态 | 原因 |
|---|---|---|
| Microsoft Intelligent Cloud / AWS / Google Cloud 的收入增长趋势 | COMPARE_WITH_NOTES | 同为公司报告分部，但具体产品和服务范围不同 |
| 三个云分部的营业利润率 | COMPARE_WITH_NOTES | 成本分摊、折旧、产品组合和分部定义不同 |
| Microsoft Cloud 491 亿美元与 AWS / Google Cloud 收入 | NOT_COMPARABLE | Microsoft Cloud 为公司 KPI，范围更宽 |
| Azure and other cloud services +40% 与 AWS / Google Cloud 收入增速 | COMPARE_WITH_NOTES | Azure 只披露增长率；指标范围和确认口径并不相同 |
| 各公司 RPO / Backlog / 服务承诺 | NOT_COMPARABLE | 合同期限、分部范围、是否仅包含一年以上合同及确认条件不同 |

## 5. 资本投入与基础设施成本

| 公司 | Q3 2025 / FY26 Q1 披露值 | 上年同期 | 同比变化 | 公司原始口径 |
|---|---:|---:|---:|---|
| Microsoft | 19.394 | 14.923 | +30.0% | 现金流量表 Additions to property and equipment |
| Amazon | 34.2 | 21.3 | +60.6% | 公司披露 Cash capital expenditures |
| Alphabet | 23.953 | 17.197 | +39.3% | 公司披露 Purchases of property and equipment |

**不可直接排名。** Amazon 的 Cash capital expenditures 与投资活动现金流及其公司定义相关；Microsoft 和 Alphabet 的数值来自固定资产新增 / 购买项目，租赁资产、应付未付采购和其他投资的处理不同。它们可以说明各公司本季度基础设施相关现金投入都在上升，但不是统一定义的 AI CapEx。

补充观察：

- Microsoft 折旧费用约 71 亿美元，上年同期约 47 亿美元；公司还披露 Intelligent Cloud 毛利率百分比受到 AI 基础设施规模化影响。
- Amazon 现金资本开支大部分用于技术基础设施（公司称多数支持 AWS 增长），同时也包括履约网络新增能力。Amazon 将部分服务器与网络设备使用年限由六年改为五年，Q3 增加折旧约 3.92 亿美元。
- Alphabet Q3 固定资产购买约 239.53 亿美元；截至 2025-09-30，技术基础设施资产约 1,841.07 亿美元。公司披露技术基础设施资产约 60% 为服务器及网络设备，其余包括数据中心土地、建筑物和相关资产。

## 6. 合同储备和需求信号

| 公司 | 本期披露 | 业务范围 | 状态 |
|---|---:|---|---|
| Microsoft Commercial RPO | 392 | 商业业务剩余履约义务；全部公司 RPO 为 398 | REPORTED |
| Amazon AWS 长期合同承诺 | 约 200 | 原始合同期限超过一年的未来 AWS 服务承诺；加权平均剩余期限 3.8 年 | REPORTED |
| Alphabet Google Cloud backlog | 155 | Google Cloud backlog | REPORTED |

这些指标均支持“已有未来服务或履约承诺”的判断，但不代表相同的订单口径，也不代表全部金额会在同一时间确认收入。Amazon 特别说明，长期合同承诺的收入确认主要受客户实际使用影响。

**本报告不将三项数据排序，也不将它们加总成行业需求。**

## 7. 主要结论与证据

| Claim ID | 结论 | 类型 | 状态 | 支持证据 | 限制 / 反向证据 |
|---|---|---|---|---|---|
| C-01 | 三家公司集团收入同比均增长 | calculated_fact | SUPPORTED | E-PC-01、E-PC-02、E-PC-03 | 集团业务组合不同，增长率也受汇率影响 |
| C-02a | 三家公司披露的云业务收入均同比增长 | reported_fact | SUPPORTED | E-PC-04、E-PC-05、E-PC-06 | 各公司云业务定义不同；不能据此作跨公司同口径排名 |
| C-02b | 按各公司自身口径计算，云业务收入增速均高于各自集团收入增速 | calculated_fact | SUPPORTED | E-PC-04、E-PC-05、E-PC-06；MT-PC-MSFT-IC-REV-GROWTH、MT-PC-AMZN-AWS-REV-GROWTH、MT-PC-GOOG-CLOUD-REV-GROWTH、MT-PC-MSFT-REV-GROWTH、MT-PC-AMZN-REV-GROWTH、MT-PC-GOOG-REV-GROWTH | 仅比较公司内部增长率；不同云业务范围仍不可直接排名 |
| C-03 | 云分部利润增长速度和利润率变化不同 | calculated_fact | SUPPORTED | E-PC-07、E-PC-08、E-PC-09 | 成本分配、折旧和特殊费用不同 |
| C-04 | 三家公司基础设施投入同比增加 | reported_fact | SUPPORTED | E-PC-10、E-PC-11、E-PC-12 | CapEx 口径不统一，不能据此排序 |
| C-05 | 三家公司均披露未来合同或履约承诺 | reported_fact | SUPPORTED | E-PC-13、E-PC-14、E-PC-15 | RPO / Backlog / 合同承诺定义不同 |
| C-06 | 仅凭现有披露不能判断行业总需求是否超过总供给 | analyst_inference | SUPPORTED | 上述来源覆盖范围及其口径限制 | 这是对当前证据边界的判断，不代表已完成行业供需研究；仍需行业产能、客户利用率、交付周期和供应商数据 |

## 8. 计算轨迹

| Metric Trace ID | 计算 | 结果 |
|---|---|---:|
| MT-PC-MSFT-REV-GROWTH | 77,673 / 65,585 - 1 | 18.43% |
| MT-PC-MSFT-IC-REV-GROWTH | 30,897 / 24,092 - 1 | 28.24% |
| MT-PC-AMZN-REV-GROWTH | 180,169 / 158,877 - 1 | 13.40% |
| MT-PC-AMZN-AWS-REV-GROWTH | 33,006 / 27,452 - 1 | 20.23% |
| MT-PC-GOOG-REV-GROWTH | 102,346 / 88,268 - 1 | 15.97% |
| MT-PC-GOOG-CLOUD-REV-GROWTH | 15,157 / 11,353 - 1 | 33.51% |
| MT-PC-MSFT-IC-MARGIN | 13,391 / 30,897 | 43.34% |
| MT-PC-AMZN-AWS-MARGIN | 11,434 / 33,006 | 34.64% |
| MT-PC-GOOG-CLOUD-MARGIN | 3,594 / 15,157 | 23.71% |
| MT-PC-MSFT-PPE-GROWTH | 19,394 / 14,923 - 1 | 29.96% |
| MT-PC-AMZN-CASH-CAPEX-GROWTH | 34.2 / 21.3 - 1 | 60.56% |
| MT-PC-GOOG-PPE-GROWTH | 23,953 / 17,197 - 1 | 39.29% |
| MT-PC-GOOG-OI-EX-EC-MARGIN | 34,685 / 102,346 | 33.89% |

金额单位为百万美元或十亿美元，按各行原始单位计算；金额换算为十亿美元时除以 1,000。比率保留两位小数。

## 9. 未解决事项

| ID | 事项 | 状态 | 对报告的影响 |
|---|---|---|---|
| U-01 | 没有统一定义的 AI CapEx 字段 | NOT_REPORTED / NOT_COMPARABLE | 不能计算三家公司 AI 专项投入排名 |
| U-02 | Azure 绝对收入未在本次资料中单独披露 | NOT_REPORTED | 不计算 Azure 绝对收入或份额 |
| U-03 | 三家公司云分部成本分摊边界不同 | OPEN | 云利润率只做各公司内部趋势观察 |
| U-04 | RPO / Backlog / 长期服务承诺定义不同 | NOT_COMPARABLE | 不进行合同储备排名 |
| U-05 | 没有外部、许可的数据中心供给和客户利用率数据 | NOT_SEARCHED / OUT_OF_SCOPE | 不能判断全行业供需缺口 |
| U-06 | 报告尚未由实际覆盖各公司的分析师签核 | PENDING_REVIEW | 不能标记为业务验收 PASS |

## 10. 来源清单

| Source Document ID | 文件 | 首次公开 / SEC 接收时间 | 本次重新读取 | 版本 / Hash | 报告期 | URL |
|---|---|---|---|---|---|---|
| S1 | Microsoft FY2026 Q1 Earnings Release | 2025-10-29（网页只显示日期） | 2026-12-26T04:03:26Z | IR 页面；未计算 SHA-256 | 截至 2025-09-30 的季度 | [Microsoft Investor Relations](https://www.microsoft.com/en-us/Investor/earnings/FY-2026-Q1/press-release-webcast) |
| S2 | Microsoft Form 10-Q，Accession 0001193125-25-256321 | Accepted：2025-10-29 16:10:48；Filing Date：2025-10-29 | 2026-12-26T04:03:26Z | Accession 已记录；未计算 SHA-256 | 截至 2025-09-30 的季度 | [SEC Form 10-Q](https://www.sec.gov/Archives/edgar/data/789019/000119312525256321/msft-20250930.htm) |
| S3 | Amazon Q3 2025 Earnings Release | 2025-10-30（网页只显示日期） | 2026-12-26T04:03:26Z | IR 页面；未计算 SHA-256 | 截至 2025-09-30 的季度 | [Amazon Investor Relations](https://ir.aboutamazon.com/news-release/news-release-details/2025/Amazon-com-Announces-Third-Quarter-Results/default.aspx) |
| S4 | Amazon Form 10-Q，Accession 0001018724-25-000123 | Accepted：2025-10-30 18:18:21；Filing Date：2025-10-31 | 2026-12-26T04:03:26Z | Accession 已记录；未计算 SHA-256 | 截至 2025-09-30 的季度 | [SEC Form 10-Q](https://www.sec.gov/Archives/edgar/data/1018724/000101872425000123/amzn-20250930.htm) |
| S5 | Alphabet Q3 2025 Earnings Release，8-K Exhibit | 2025-10-29（8-K received 16:02:10） | 2026-12-26T04:03:26Z | 8-K Exhibit；未计算 SHA-256 | 截至 2025-09-30 的季度 | [Alphabet 8-K Exhibit](https://d18rn0p25nwr6d.cloudfront.net/CIK-0001652044/0a2dacfc-84b9-4ca4-b759-7c5ffa143414.html) |
| S6 | Alphabet Form 10-Q，Accession 0001652044-25-000091 | Accepted：2025-10-29 21:55:01；Filing Date：2025-10-30 | 2026-12-26T04:03:26Z | Accession 已记录；未计算 SHA-256 | 截至 2025-09-30 的季度 | [SEC Form 10-Q](https://www.sec.gov/Archives/edgar/data/1652044/000165204425000091/goog-20250930.htm) |

所有来源在 2025-11-01 的 As-of 截止前已公开。检索时间为 2026-12-26；本报告依据来源首次公开时间还原历史可用资料。原始字节和 SHA-256 未保存；对象存储归档为可选增强。当前未连接必选 Snowflake 数据源，因此尚未生成正式数据版本 / Snapshot。

### 主要证据定位

| Evidence ID | 来源 | 原文位置 / 内容 |
|---|---|---|
| E-PC-01 | S2 | Microsoft Consolidated Statements of Income：合并收入及营业利润 |
| E-PC-02 | S4 | Amazon Note—Segment Information：AWS / Consolidated Net Sales、Operating Income |
| E-PC-03 | S6 | Alphabet Consolidated Statements of Income：收入、营业利润 |
| E-PC-04 | S1、S2 | Microsoft Cloud、Azure and other cloud services、Intelligent Cloud 披露 |
| E-PC-05 | S3、S4 | Amazon AWS Q3 Net Sales、Operating Income 和同比增长 |
| E-PC-06 | S5、S6 | Google Cloud 收入、营业利润和分部成本 |
| E-PC-07 | S2 | Microsoft Intelligent Cloud Segment Information |
| E-PC-08 | S4 | Amazon AWS Segment Information 及服务器折旧估计变化 |
| E-PC-09 | S6 | Alphabet Note—Segment Information；Google Cloud 收入和营业利润 |
| E-PC-10 | S2 | Microsoft Consolidated Statements of Cash Flows：固定资产新增 |
| E-PC-11 | S4 | Amazon MD&A：Q3 Cash capital expenditures 34.2 / 21.3 |
| E-PC-12 | S5 | Alphabet Q3 cash flow reconciliation：Purchases of property and equipment 23.953 / 17.197 |
| E-PC-13 | S1、S2 | Microsoft Commercial RPO 392 |
| E-PC-14 | S4 | Amazon Note—Unearned Revenue：AWS 长期合同服务承诺约 200 |
| E-PC-15 | S5 | Alphabet Earnings Release：Google Cloud backlog 155 |

## 11. 审核和交付状态

| 项目 | 结果 |
|---|---|
| 三家公司关键财务数字 | 已回到公司公告 / SEC 10-Q 并复算；待分析师签核 |
| 云业务口径 | 已拆分公司 KPI 与报告分部；需要行业分析师确认比较用途 |
| CapEx 口径 | 已逐家公司注明原始字段；未进行严格排名 |
| 特殊费用和折旧调整 | 已分别标识 Amazon FTC / severance / useful-life change 与 Alphabet EC fine |
| As-of | 所列来源的首次公开时间均早于截止日 |
| 行业供需结论 | 未作出供需缺口判断；缺少外部供给与利用率数据 |
| Deep Agents / Snowflake 数据版本 | 未生成；LangSmith / S3 为可选组件且未接入 |
| 分析师节省时间、报告成本 | 未测量 |
| 交付状态 | Draft for analyst review；不是生产验收 PASS |

## 下一步

由三家公司覆盖分析师共同确认指标定义、分部口径和特殊费用处理；再把来源清单和指标映射录入正式数据层，执行相同报告并记录真实运行成本。

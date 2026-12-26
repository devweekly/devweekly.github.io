---
title: "ER-01：Microsoft FY2026 Q1 Earnings Review"
date: 2026-12-26
status: Draft for analyst review
tags: [Finance, Earnings Review, Microsoft, Cloud, AI Infrastructure]
---

# ER-01：Microsoft FY2026 Q1 Earnings Review

## 报告信息

| 字段 | 内容 |
|---|---|
| report_id / version | ER-01-MSFT-FY2026Q1 / 1.0 |
| 任务 | 单公司季度业绩回顾 |
| 主体 | Microsoft Corporation（MSFT，CIK 0000789019） |
| 报告期间 | FY2026 Q1，2025-07-01 至 2025-09-30 |
| 期末日 | 2025-09-30 |
| As-of | 2025-11-01 23:59:59 America/New_York |
| 来源范围 | Microsoft Investor Relations、SEC Form 10-Q |
| 运行编号 | RUN-ER-01-2026-12-26-MANUAL |
| 数据快照 | 未建立 Snowflake 数据版本 / Snapshot；本报告使用下列固定来源版本。S3 / Parquet 归档为可选 |
| 方法字典 | 首期金融指标字典；具体字段见本文 |
| 报告状态 | Draft for analyst review |
| 生产链状态 | 尚未通过必选的 Deep Agents + Snowflake POC 运行；待分析师核验和签字 |

> 本报告是一份按既定 Recipe 执行的来源核验报告草稿。资料来自官方披露，数字和计算已独立复算；但本次没有连接项目的 Deep Agents Runtime 和 Snowflake 数据源；MCP、S3、DuckDB、LangSmith 均为可选且本轮未使用，也没有业务分析师签核。因此不能将它记为生产系统验收通过。本文的 Fact ID、Evidence ID 和 Metric Trace ID 是报告内的追溯编号，不代表已写入正式数据表。

## 1. 执行摘要

1. **收入和营业利润均保持较快增长。** Microsoft FY2026 Q1 收入为 776.73 亿美元，同比增长 18.4%；营业利润为 379.61 亿美元，同比增长 24.3%。营业利润率从上年同期约 46.6% 升至 48.9%。[C-01]
2. **云业务增速高于集团整体。** Microsoft Cloud 收入为 491 亿美元，同比增长 26%；Azure and other cloud services 收入增长 40%。Commercial RPO 为 3,920 亿美元，同比增长 51%。[C-02]
3. **云基础设施投入正在推高成本。** Intelligent Cloud 收入增长约 28.2%，营业利润增长约 27.5%，但该分部营业利润率由约 43.6% 略降至 43.3%。公司解释，Azure 增长带来成本上升，AI 基础设施扩张压低了毛利率百分比，部分被 Azure 效率改善抵消。[C-03]
4. **资本投入和折旧均明显增加。** 本季度现金流量表中的固定资产新增为 193.94 亿美元，同比增长约 30%；折旧费用约 71 亿美元，上年同期约 47 亿美元。后者增加约 51%。这些指标显示基础设施扩张的现金和折旧成本已经体现在报表中，但不能把所有固定资产投入都归因为 AI。[C-04]
5. **合同储备较大，但不等于短期收入。** Commercial RPO 为 3,920 亿美元；公司披露全部 RPO 为 3,980 亿美元，并预计约 40% 在未来 12 个月确认。RPO 是未来履约义务，不是现金收入，也不是全部来自 Azure。[C-05]

**本期判断：** Microsoft 的增长和盈利表现强；云与 AI 需求相关指标增长明显，同时基础设施成本在上升。下一步应重点观察 Azure 增长能否持续、基础设施效率能否抵消折旧和运维成本，以及 RPO 按期转化为收入的速度。现有材料不足以单独证明整个 AI 云市场存在供不应求。

## 2. 研究范围与方法

本报告只回答 Microsoft FY2026 Q1 已公开的经营表现、云业务指标、资本投入和主要成本变化。没有使用 As-of 之后发布的季度结果或后续重述资料。

- 公司披露值优先保留原口径；
- 同比增长率按本期除以上年同期减一复算；
- 利润率由相同分部、同一期间的营业利润除以收入；
- 公司 KPI 与 SEC 报告分部数据分开列示；
- 不把 Microsoft Cloud、Azure and other cloud services 与 Intelligent Cloud 当成同一个指标。

## 3. 关键财务指标

金额单位均为十亿美元；百分比为公司披露或按所列原始值计算。

| 指标 | FY2026 Q1 | FY2025 Q1 | 同比 / 变化 | 状态 | Fact ID / 来源 |
|---|---:|---:|---:|---|---|
| 合并收入 | 77.673 | 65.585 | +18.4%（公司披露 +18%） | REPORTED + CALCULATED | F-MSFT-REV-2601 / S2 |
| 合并营业利润 | 37.961 | 30.552 | +24.3%（公司披露 +24%） | REPORTED + CALCULATED | F-MSFT-OI-2601 / S2 |
| GAAP 净利润 | 27.747 | 24.667 | +12.5%（公司披露 +12%） | REPORTED + CALCULATED | F-MSFT-NI-2601 / S2 |
| GAAP 摊薄 EPS | $3.72 | $3.30 | +12.7%（公司披露 +13%） | REPORTED + CALCULATED | F-MSFT-EPS-2601 / S2 |
| Microsoft Cloud 收入 | 49.1 | — | +26% | REPORTED，公司 KPI | F-MSFT-MSCLOUD-2601 / S1 |
| Azure and other cloud services | 未披露绝对值 | — | +40% | REPORTED，公司 KPI | F-MSFT-AZURE-GROWTH-2601 / S1 |
| Intelligent Cloud 分部收入 | 30.897 | 24.092 | +28.2%（公司披露 +28%） | REPORTED + CALCULATED | F-MSFT-IC-REV-2601 / S2 |
| Intelligent Cloud 分部营业利润 | 13.391 | 10.503 | +27.5%（公司披露约 +27%） | REPORTED + CALCULATED | F-MSFT-IC-OI-2601 / S2 |
| Intelligent Cloud 分部营业利润率 | 43.3% | 43.6% | -0.25 个百分点 | CALCULATED | MT-MSFT-IC-MARGIN-2601 / S2 |
| 固定资产新增（现金流量表） | 19.394 | 14.923 | +30.0% | REPORTED + CALCULATED | F-MSFT-PPE-2601 / S2 |
| 折旧费用 | 约 7.1 | 约 4.7 | +51.1%（按披露四舍五入值计算） | REPORTED + CALCULATED | F-MSFT-DEP-2601 / S2 |
| Commercial RPO | 392 | — | +51% | REPORTED，公司披露 | F-MSFT-RPO-2601 / S1、S2 |

### 口径说明

- Microsoft Cloud 是公司自定义 KPI，覆盖多个商业和消费云产品。
- Azure and other cloud services 只披露增长率，不能根据 Intelligent Cloud 总收入反推 Azure 绝对收入。
- Intelligent Cloud 是报告分部，除 Azure 外还包括服务器产品和企业服务。它不能直接替代 Microsoft Cloud。
- Microsoft 的 Non-GAAP 净利润约 308.33 亿美元，排除了 OpenAI 投资相关影响；本报告以 GAAP 净利润作为主数据，不与其他公司的未调整净利润混用。

## 4. 经营变化与管理层表述

### 4.1 收入增长与利润改善

集团收入同比增长 18.4%，营业利润增长 24.3%，营业利润率提升约 2.29 个百分点。利润增长快于收入，说明本季度集团整体经营杠杆改善。

不过，集团利润率不能代替云业务利润率。不同业务分部的产品结构、成本分摊和收入确认方式不同，必须分开查看。

### 4.2 Azure 增长和成本变化

Intelligent Cloud 收入从 240.92 亿美元增至 308.97 亿美元，营业利润从 105.03 亿美元增至 133.91 亿美元。收入和营业利润均增长，但分部营业利润率略有下降。

公司在 10-Q 中说明：
- Azure 增长带动该分部收入和成本增加；
- Intelligent Cloud 的营业成本同比增加约 37 亿美元，增幅约 43%；
- 毛利额增长，但毛利率百分比下降，原因包括 AI 基础设施规模扩大；Azure 效率提升部分抵消了这一影响。

这说明当前投入和折旧已对分部成本结构产生影响。现有披露没有给出单独的 Azure 资本回报率或 AI 工作负载单位经济性，因此不能据此计算 AI 投资回报。

### 4.3 资本投入和折旧

本季度固定资产新增为 193.94 亿美元，较上年同期的 149.23 亿美元增加约 30%。折旧费用由约 47 亿美元升至约 71 亿美元。

截至 2025-09-30，固定资产采购应付款约 186 亿美元；截至 2025-06-30 为 69 亿美元。应付款余额是资产采购的未付款部分，不应与本季度现金流量表固定资产新增直接相加后称为现金 CapEx。

公司说明未来仍将投资于云产品、数据中心、AI 基础设施和训练。该说明能支持“持续投入”的判断，但不能证明所有固定资产新增都用于 AI。

### 4.4 合同储备

截至 2025-09-30，全部 RPO 为 3,980 亿美元，其中商业部分为 3,920 亿美元。公司预计约 40% 的全部 RPO 在未来 12 个月确认，其余在之后期间确认。

RPO 是收入确认前的履约义务指标，受合同期限、客户使用和履约时间影响。它不能直接视为订单现金额，也不能全部归到 Azure。

## 5. 重要结论和证据

| Claim ID | 结论 | 类型 | 状态 | 支持证据 | 限制 / 反向证据 | 风险 |
|---|---|---|---|---|---|---|
| C-01 | 收入、营业利润和集团营业利润率同比改善 | calculated_fact | SUPPORTED | E-MSFT-01、E-MSFT-02 | 仅覆盖单季度，不能据此推断全年 | Medium |
| C-02 | Microsoft Cloud、Azure 增长较快，Commercial RPO 增长 | reported_fact | SUPPORTED | E-MSFT-03、E-MSFT-04 | 公司 KPI 与分部口径不同；RPO 不等于短期收入 | Medium |
| C-03 | Intelligent Cloud 收入和营业利润同比增长，分部营业利润率略降 | calculated_fact | SUPPORTED | E-MSFT-05 | 分部数据不能分离 Azure 与 AI 工作负载的独立利润 | High |
| C-03b | 管理层将 Intelligent Cloud 毛利率承压部分归因于 AI 基础设施规模化 | management_statement | SUPPORTED | E-MSFT-06 | 管理层解释不能单独证明 AI 投入的因果贡献 | High |
| C-04 | 固定资产投入与折旧同比明显增加 | calculated_fact | SUPPORTED | E-MSFT-07、E-MSFT-08 | 固定资产新增并非全部归属于云或 AI | Medium |
| C-05 | RPO 提供未来履约义务信号 | reported_fact | SUPPORTED | E-MSFT-04、E-MSFT-09 | 未披露的客户使用节奏和取消 / 延期风险不能推断 | Medium |

### 证据位置

| Evidence ID | 来源 | 原文位置 / 内容 |
|---|---|---|
| E-MSFT-01 | S2 | Consolidated Statements of Income：收入 77,673；上年同期 65,585（百万美元） |
| E-MSFT-02 | S2 | Consolidated Statements of Income：营业利润 37,961 / 30,552；净利润 27,747 / 24,667；摊薄 EPS 3.72 / 3.30 |
| E-MSFT-03 | S1 | FY26 Q1 Earnings Release，Business Highlights：Microsoft Cloud 收入 49.1，增长 26%；Azure and other cloud services 增长 40% |
| E-MSFT-04 | S1、S2 | Commercial RPO 增长 51% 至 392；10-Q 的 RPO / Unearned Revenue 说明 |
| E-MSFT-05 | S2 | Note—Segment Information：Intelligent Cloud 收入 30,897 / 24,092；营业利润 13,391 / 10,503 |
| E-MSFT-06 | S2 | MD&A—Intelligent Cloud：成本、Azure 增长和 AI 基础设施规模化对毛利率的影响 |
| E-MSFT-07 | S2 | Consolidated Statements of Cash Flows：Additions to property and equipment 19,394 / 14,923 |
| E-MSFT-08 | S2 | 10-Q 折旧披露：折旧费用约 7.1 / 4.7；固定资产采购应付款 18.6 / 6.9 |
| E-MSFT-09 | S2 | Note—Unearned Revenue / Remaining Performance Obligations：总 RPO 398；其中商业部分 392；约 40% 预计 12 个月内确认 |

## 6. 计算轨迹

| Metric Trace ID | 计算 | 输入 Fact ID | 结果 |
|---|---|---|---:|
| MT-MSFT-REV-GROWTH-2601 | 77,673 / 65,585 - 1 | F-MSFT-REV-2601 | 18.43% |
| MT-MSFT-OI-GROWTH-2601 | 37,961 / 30,552 - 1 | F-MSFT-OI-2601 | 24.25% |
| MT-MSFT-OPM-2601 | 37,961 / 77,673 | F-MSFT-OI-2601、F-MSFT-REV-2601 | 48.87% |
| MT-MSFT-OPM-PRIOR-2601 | 30,552 / 65,585 | 上年同期收入、营业利润 | 46.58% |
| MT-MSFT-OPM-CHANGE-2601 | 48.87% - 46.58% | 上述两个 Trace | +2.29 个百分点 |
| MT-MSFT-IC-MARGIN-2601 | 13,391 / 30,897 | F-MSFT-IC-OI-2601、F-MSFT-IC-REV-2601 | 43.34% |
| MT-MSFT-IC-MARGIN-PRIOR-2601 | 10,503 / 24,092 | 上年同期分部 Fact | 43.60% |
| MT-MSFT-IC-MARGIN-CHANGE-2601 | 43.34% - 43.60% | 上述两个 Trace | -0.25 个百分点 |
| MT-MSFT-PPE-GROWTH-2601 | 19,394 / 14,923 - 1 | F-MSFT-PPE-2601 | 29.96% |
| MT-MSFT-DEP-GROWTH-2601 | 7.1 / 4.7 - 1 | F-MSFT-DEP-2601 | 约 51.1% |

金额单位为百万美元；显示为十亿美元的披露数字已按十亿美元换算。比率保留两位小数，百分点变化由未四舍五入值计算。

## 7. 未解决事项和分析师待核验

| ID | 事项 | 对结论的影响 | 状态 |
|---|---|---|---|
| U-01 | Azure 单独收入绝对值未在本次选取的公开指标表中披露 | 只能使用 Azure 增长率，不应反推收入 | NOT_REPORTED |
| U-02 | Microsoft Cloud KPI 与 Intelligent Cloud 分部边界不同 | 不可把 49.1 与 30.897 视为同一指标 | OPEN |
| U-03 | 固定资产新增并不等同纯 AI 数据中心投入 | AI 投资回报无法由此单独计算 | OPEN |
| U-04 | RPO 的确认节奏受履约、合同期限和客户使用影响 | 不应直接等同未来 12 个月收入承诺 | OPEN |
| U-05 | 本报告尚未由实际使用团队分析师签核 | 不能标记为业务验收 PASS | PENDING_REVIEW |

## 8. 来源清单

| Source Document ID | 文件 | 首次公开 / SEC 接收时间 | 本次重新读取 | 版本 / Hash | 报告期 | URL |
|---|---|---|---|---|---|---|
| S1 | Microsoft FY2026 Q1 Earnings Release | 2025-10-29（网页只显示日期，未显示时分） | 2026-12-26T04:03:26Z | 官方 IR 页面；未保存原始字节，未计算 SHA-256 | 截至 2025-09-30 的季度 | [Microsoft Investor Relations](https://www.microsoft.com/en-us/Investor/earnings/FY-2026-Q1/press-release-webcast) |
| S2 | Microsoft Form 10-Q，Accession 0001193125-25-256321 | SEC Accepted：2025-10-29 16:10:48；Filing Date：2025-10-29 | 2026-12-26T04:03:26Z | Accession 0001193125-25-256321；未保存原始字节，未计算 SHA-256 | 截至 2025-09-30 的季度 | [SEC Form 10-Q](https://www.sec.gov/Archives/edgar/data/789019/000119312525256321/msft-20250930.htm) |

S1 / S2 的公开时间早于 As-of。资料在本次复核时重新读取，检索时间为 2026-12-26；本报告按原始披露公开时间还原 2025-11-01 的可用信息。未使用 As-of 后发布的公司季度报告。原始字节和 SHA-256 尚未采集；对象存储归档属于可选增强。本次未连接必选 Snowflake 数据源，因此尚未建立正式数据版本 / Snapshot。

## 9. 审核与交付记录

| 项目 | 结果 |
|---|---|
| 关键财务数字 | 已对照 S2 原始财报并独立计算；待业务分析师再次签核 |
| Critical Claim | 当前草稿没有标记为已批准的投资结论；待分析师复核 |
| As-of / 许可 | 本次只使用公开官方 IR / SEC 文件；公开时间在截止前 |
| 反向证据 | 已纳入分部成本增加、AI 基础设施对毛利率的影响和 RPO 确认限制 |
| LangSmith Trace | 未生成 |
| Snowflake 数据版本 / Snapshot | 未生成 |
| 原始文件归档 | 未写入对象存储（可选能力） |
| 人工基线 / 节省时间 | 未测量 |
| 模型、工具与数据总成本 | 未测量 |
| 交付状态 | Draft for analyst review；不是生产验收 PASS |

## 下一步

由 Microsoft 覆盖分析师逐项确认指标映射、分部边界、成本解释和报告结论；然后用正式业务工具重新执行同一任务，生成稳定的 Fact、Evidence、Metric Trace 和运行快照。

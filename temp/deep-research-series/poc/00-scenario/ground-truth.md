# POC-0：Ground Truth — Initial Evidence Anchors

> 本文件是第一版可审阅的 Ground Truth 草案。它记录从公司发布的原始披露中可直接复核的关键锚点，不声称已经完成全部 9 个季度数据的最终标准化。完整数字仍需用每份 10-Q / 10-K、Financial Statements 和原始 XBRL 二次核对。

## 1. 统一期间

| Analysis Period | End Date | Microsoft Fiscal Label | As-of |
|---|---|---|---|
| 2025 Q1 | 2025-03-31 | FY2025 Q3 | 2025-11-01 |
| 2025 Q2 | 2025-06-30 | FY2025 Q4 | 2025-11-01 |
| 2025 Q3 | 2025-09-30 | FY2026 Q1 | 2025-11-01 |

## 2. 初始披露锚点

### Microsoft

| Period | Consolidated Revenue | Operating Income | Microsoft Cloud Revenue | Microsoft Cloud YoY | Azure & Other Cloud Services YoY | Other Demand Signal |
|---|---:|---:|---:|---:|---:|---|
| Q1 | $70.1B | $32.0B | $42.4B | +20% | +33% | Intelligent Cloud revenue $26.8B (+21%) |
| Q2 | $76.4B | $34.3B | $46.7B | +27% | +39% | Azure surpassed $75B annual revenue, +34% for FY2025 |
| Q3 | $77.7B | $38.0B | $49.1B | +26% | +40% | Commercial RPO $392B (+51% YoY); Intelligent Cloud revenue $30.9B (+28%) |

来源：[FY25 Q3](https://www.microsoft.com/en-us/investor/earnings/fy-2025-q3/press-release-webcast)、[FY25 Q4](https://www.microsoft.com/en-us/Investor/earnings/fy-2025-Q4/press-release-webcast)、[FY26 Q1](https://www.microsoft.com/en-us/Investor/earnings/FY-2026-Q1/press-release-webcast)。

### Amazon

| Period | Net Sales | AWS Revenue | AWS YoY Growth | AWS Operating Income | Consolidated Operating Income / Caveat |
|---|---:|---:|---:|---:|---|
| Q1 | $155.7B | $29.3B | +17% | $11.5B | $18.4B |
| Q2 | $167.7B | $30.9B | +17.5% | $10.160B | $19.2B |
| Q3 | $180.2B | $33.0B | +20% | $11.434B | $17.4B; includes $2.5B FTC settlement and $1.8B estimated severance; company disclosed $21.7B excluding these charges |

来源：[Q1 Results](https://ir.aboutamazon.com/news-release/news-release-details/2025/Amazon-com-Announces-First-Quarter-Results/)、[Q2 Results](https://ir.aboutamazon.com/news-release/news-release-details/2025/Amazon-com-Announces-Second-Quarter-Results/)、[Q3 Results](https://ir.aboutamazon.com/news-release/news-release-details/2025/Amazon-com-Announces-Third-Quarter-Results/)、[Q2 10-Q](https://www.sec.gov/Archives/edgar/data/1018724/000101872425000086/amzn-20250630.htm)、[Q3 10-Q](https://www.sec.gov/Archives/edgar/data/1018724/000101872425000123/amzn-20250930.htm)。

### Alphabet

| Period | Consolidated Revenue | Google Cloud Revenue | Google Cloud Operating Income | Google Cloud Segment Margin | CapEx / Demand Signal |
|---|---:|---:|---:|---:|---|
| Q1 | $90.234B | $12.260B | $2.177B | 17.8% | Cash purchases of PPE $17.197B |
| Q2 | $96.428B | $13.624B | $2.826B | 20.7% | Q2 call reported CapEx $22.4B; Cloud backlog $106B (+18% QoQ, +38% YoY) |
| Q3 | $102.346B | $15.157B | $3.594B | 23.7% | Q3 call reported CapEx $24.0B; Cloud backlog $155B (+46% QoQ, +82% YoY) |

Alphabet Cloud Segment Margin = Google Cloud Segment Operating Income / Google Cloud Revenue. Q1 cash CapEx comes from the SEC cash flow statement; Q2 and Q3 call-reported CapEx are rounded management values. Later standardization must use the cash flow statement for all periods or explicitly preserve management-reported amounts as a separate series.

来源：[Q1 10-Q](https://www.sec.gov/Archives/edgar/data/1652044/000165204425000043/goog-20250331.htm)、[Q2 10-Q](https://www.sec.gov/Archives/edgar/data/1652044/000165204425000062/goog-20250630.htm)、[Q3 10-Q](https://www.sec.gov/Archives/edgar/data/1652044/000165204425000091/goog-20250930.htm)、[Q1 Call](https://abc.xyz/investor/events/event-details/2025/2025-Q1-Earnings-Call/)、[Q2 Call](https://abc.xyz/investor/events/event-details/2025/2025-Q2-Earnings-Call/default.aspx)、[Q3 Call](https://abc.xyz/investor/events/event-details/2025/2025-q3-earnings-call-2025-4oi4bac_q9/default.aspx)。

## 3. 已验证的计算锚点

以下计算只使用上表中列出的公司披露值，四舍五入到 0.1 个百分点：

| Company / Metric | Q1 | Q2 | Q3 | Formula / Note |
|---|---:|---:|---:|---|
| Microsoft Consolidated Operating Margin | 45.7% | 44.9% | 48.9% | Operating Income / Revenue；Q1 / Q2 / Q3 使用公司披露的四舍五入值 |
| Amazon Consolidated Operating Margin | 11.8% | 11.4% | 9.7% | Q3 reported margin 受到特殊费用影响；不应只用正常化数字替代 GAAP |
| Alphabet Google Cloud Segment Margin | 17.8% | 20.7% | 23.7% | Google Cloud Segment OI / Google Cloud Revenue |
| Alphabet Gross Margin | 59.7% | 59.5% | 59.6% | (Revenue - Cost of Revenue) / Revenue |
| Microsoft Gross Margin | 68.7% | 待完整提取 | 69.1% | (Revenue - Cost of Revenue) / Revenue |
| Amazon Gross Margin | 不作横向比较 | 不作横向比较 | 不作横向比较 | Amazon 的成本分类与另外两家不完全一致；使用 Operating Margin 做共同比较 |

## 4. 必须保留的口径差异

1. **Microsoft Cloud vs Azure**：Microsoft Cloud 是聚合指标；Azure and other cloud services 只披露增长率，不披露与 AWS / Google Cloud 完全同口径的独立收入。Intelligent Cloud 分部也包含 Azure 之外的产品。
2. **Amazon AWS**：AWS segment net sales 和 operating income 是正式分部数据；AWS 的利润率不能与 Microsoft Cloud / Intelligent Cloud 或 Google Cloud 的利润率不加说明地比较。
3. **Alphabet Google Cloud**：包括 GCP、Google Workspace 等；分部 operating income 含管理层对基础设施成本的分配。
4. **Backlog / RPO**：Microsoft commercial RPO 与 Google Cloud backlog 的定义、期限、分部覆盖和合同结构不同；不得放在同一条数值排名上。
5. **CapEx**：Alphabet 管理层披露的季度 CapEx 与现金流量表 Purchases of Property and Equipment 需分开记录。Microsoft 和 Amazon 还需检查融资租赁/非现金资产增加是否显著。
6. **Amazon Q3 special items**：Q3 GAAP operating income 包含 $4.3B 特殊费用；公司给出不含这些费用的 $21.7B 口径，二者都应保留。
7. **Alphabet Q3 EC fine**：Q3 Google Services 经营结果受到 $3.5B EC fine 影响；不能直接将 Q3 margin 降低解释成云业务恶化。
8. **Gross Margin**：仅在每家公司财务报表定义明确且能复算时单独报告；跨公司核心比较优先使用 consolidated operating margin 与 cloud segment economics。

## 5. Ground Truth 还需补齐

- [ ] 从 Microsoft FY2025 Form 10-K 精确提取 FY2025 Q4 的 segment results、cost of revenue、cash CapEx 和 depreciation。
- [ ] 从 Microsoft FY2026 Q1 10-Q / earnings call 核对 Azure、RPO、CapEx / finance lease 和 depreciation 的完整定义。
- [ ] 从 Amazon Q1 10-Q 补齐现金流、AWS 精确 segment 数字及 non-cash lease additions。
- [ ] 从 Amazon Q2 / Q3 10-Q 提取同一口径现金 PPE purchases，并计算单季度值。
- [ ] 从 Alphabet Q1–Q3 10-Q 提取 cash purchases of PPE、depreciation、RPO/backlog 时间点和 cost breakdown。
- [ ] 对所有数字记录 SEC 页码/表名、原始单位、四舍五入规则和原文引用位置。
- [ ] 由人工 reviewer 对所有必需数字与原始来源二次核对。

**本文件当前适合用于确定 POC 问题和测试数据结构；Ground Truth 完整验收前，不应把它作为最终金融研究报告或投资决策依据。**

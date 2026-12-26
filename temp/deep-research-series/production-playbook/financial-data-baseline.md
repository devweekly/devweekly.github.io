# 首批业务场景：财务指标参考数据

> **状态：混合参考表，不是生产数据集。** Microsoft / Amazon / Alphabet 截至 2025-09-30 的部分 Q3 数据已在 [ER-01](./reports/ER-01-microsoft-fy2026-q1.md) 和 [PC-01](./reports/PC-01-cloud-hyperscalers-q3-2025.md) 中回到官方披露核对；2025 Q1 / Q2 的整表数据、来源文件原始字节、Hash、S3 归档和正式 Fact / Metric Trace 入库仍未完成。未在报告中明确列出的数据仍为候选值，不得当成生产数据或评测答案集。

## Microsoft

| 日历季度 | Microsoft 财季 | Consolidated Revenue | Operating Income | Microsoft Cloud Revenue | Microsoft Cloud YoY | Azure / Other Cloud YoY |
|---|---|---:|---:|---:|---:|---:|
| 2025 Q1 | FY2025 Q3 | $70.1B | $32.0B | $42.4B | +20% | +33% |
| 2025 Q2 | FY2025 Q4 | $76.4B | $34.3B | $46.7B | +27% | +39% |
| 2025 Q3 | FY2026 Q1 | $77.7B | $38.0B | $49.1B | +26% | +40% |

## Amazon

| 季度 | Net Sales | AWS Revenue | AWS YoY | AWS Operating Income | Consolidated Operating Income |
|---|---:|---:|---:|---:|---:|
| 2025 Q1 | $155.7B | $29.3B | +17% | $11.5B | $18.4B |
| 2025 Q2 | $167.7B | $30.9B | +17.5% | $10.160B | $19.2B |
| 2025 Q3 | $180.2B | $33.0B | +20% | $11.434B | $17.4B |

Amazon Q3 公司披露的特殊费用包括约 $2.5B FTC settlement 与约 $1.8B estimated severance。两项费用按披露约数机械相加后加回 reported operating income，可得到约 $21.7B 的算术参考值；但不能把它写成 Amazon 在该 10-Q 中单独披露的正式 Non-GAAP operating income。正式报告应保留 $17.422B GAAP reported 值，并分别说明费用的性质和分部影响。

## Alphabet

| 季度 | Consolidated Revenue | Google Cloud Revenue | Google Cloud Operating Income | Cloud Segment Margin |
|---|---:|---:|---:|---:|
| 2025 Q1 | $90.234B | $12.260B | $2.177B | 17.8% |
| 2025 Q2 | $96.428B | $13.624B | $2.826B | 20.7% |
| 2025 Q3 | $102.346B | $15.157B | $3.594B | 23.7% |

Cloud Segment Margin = Google Cloud Segment Operating Income / Google Cloud Revenue。

Alphabet Q3 经营表现受到 $3.5B EC fine 影响；来源在 Google Services 分部，不能误归因到 Google Cloud。

## 可以直接复算的指标

- Consolidated Operating Margin = Operating Income / Revenue。
- Cloud Segment Margin = Segment Operating Income / Segment Revenue。
- Revenue YoY = Current Period Revenue / Prior-year Comparable Period Revenue - 1。
- 单季度现金 CapEx = 当前累计 PPE Purchases - 上一个期间累计 PPE Purchases（需使用相同公司定义和财报字段）。

## 正式业务使用前必须核对

> 本节事项未全部完成前，本参考表不能整体标记为 VERIFIED。Q3 个别数字的来源核验不代表 Q1 / Q2、全部定义映射和正式数据归档均已完成。不能因为数值看起来合理或其他来源出现相同数值，就跳过原始来源定位。

- Microsoft FY2025 Q4 的季度分部数据和全年累计字段；
- 三家公司同口径现金 PPE purchases；
- 融资租赁和非现金资产新增；
- 折旧费用和管理层对折旧变化的解释；
- 每个数值的原始单位、币种、期间、表格位置；
- 每个非经常项目的分部归属和会计处理。

## 不可直接横向比较的事项

- Microsoft Cloud、Azure and other cloud services、Intelligent Cloud；
- AWS 与其他公司云分部的业务范围；
- Microsoft Commercial RPO 与 Google Cloud Backlog；
- 公司管理层称为 CapEx 的数值与现金流量表 PPE purchases；
- 各公司的 Gross Margin 成本分类。

**使用规则：** 不可比项目可以并列展示原始披露及定义，但不应合并成一个排名或统一计算指标。

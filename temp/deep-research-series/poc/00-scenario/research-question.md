# POC-0：Research Scenario — Hyperscaler Cloud / AI Demand & CapEx

## 1. 固定研究问题

**截至 2025-11-01，Microsoft、Amazon 和 Alphabet 在 2025 年 Q1–Q3 的云业务增长、AI 基础设施投入与利润表现如何变化？公开披露的云需求信号是否显示供给、产能或基础设施部署正在成为增长约束？**

本 POC 不是股票推荐，也不评估三家公司谁“最好”。它要验证 Deep Agents 是否能在一个小型、跨公司、跨季度的金融研究任务中，正确组合原始披露检索、财务指标核对、管理层表述比较和反方审查。

## 2. 公司与主体范围

| Company | Ticker | SEC CIK | 报告业务单元 |
|---|---|---:|---|
| Microsoft Corporation | MSFT | 0000789019 | Microsoft Cloud、Intelligent Cloud、Azure and other cloud services |
| Amazon.com, Inc. | AMZN | 0001018724 | AWS |
| Alphabet Inc. | GOOGL / GOOG | 0001652044 | Google Cloud |

选择理由：三家公司均为大型云基础设施提供商，拥有可访问的季度财报、投资者关系披露和结构化财务信息；同时三者报告分部与云收入定义并不完全相同，适合验证研究系统是否能保留口径差异，而不是机械地把指标并排。

## 3. 期间与 As-of

- **固定 As-of Date：2025-11-01（含）。**
- 分析期：2025 Q1、Q2、Q3。
- 报告期结束日：2025-03-31、2025-06-30、2025-09-30。
- Microsoft 财年标签分别为 FY2025 Q3、FY2025 Q4、FY2026 Q1；它们的期末日与本研究的三个日历季度期末一致。
- 允许使用的数据：仅限在 2025-11-01 当日或之前已经公开的资料。
- 排除：2025-11-02 及之后首次发布的文件、事后更正、2025Q4 / FY2026Q2 结果、当前网页中后来追加的内容。

使用历史 As-of 而不是当前最新季度，目的是让 POC 可以验证 Point-in-Time 和未来信息泄漏。

## 4. 研究目标与必答问题

### Quantitative

1. 三家公司 Q1–Q3 的 consolidated revenue、operating income 和 operating margin 如何变化？
2. 云业务各自的 Revenue、YoY Growth、Segment Operating Income / Margin 如何变化？
3. Microsoft Azure 增速、Microsoft Cloud 收入和 Commercial RPO 是否同向变化？
4. AWS 收入增长与 AWS operating income 是否同步变化？
5. Google Cloud 收入、经营利润、Backlog 与资本投入如何变化？
6. 资本投入、折旧和云业务利润率之间是否存在可观察的关联？不能从相关性直接推断因果。

### Qualitative

1. 管理层如何解释客户需求、AI 推理/训练需求、订单 / Backlog、产能和部署节奏？
2. 是否出现供给约束、服务器交付、数据中心建设、能源或折旧成本的披露？
3. 管理层的增长叙述是否有指标支持？有无反向信号或范围限制？
4. 需求信号中，哪些是已签订单 / RPO / Backlog，哪些只是管理层观点或前瞻指引？

### Contradiction / Counter-evidence

1. 是否存在增长放缓、供给约束、基础设施成本、折旧上升或资本效率下降的反向证据？
2. 是否有特殊项目、一次性费用、投资收益或会计估计变化影响某季度利润？
3. 不同公司使用的 Cloud、Azure、AWS、Google Cloud、RPO 和 Backlog 定义有哪些不可比之处？

## 5. 指标口径

### 跨公司核心指标

- Consolidated Revenue（reported GAAP）。
- Consolidated Operating Income（reported GAAP）。
- Consolidated Operating Margin = Operating Income / Revenue。
- Cloud Business Revenue（公司报告的相关业务单元，不强行定义为同一业务范围）。
- Cloud Business Segment Operating Income / Margin（仅按公司披露的分部口径）。
- Cloud Business Revenue YoY Growth（保留公司披露的 reported 与 constant-currency 两种口径）。

### 辅助指标

- Capital Expenditure：优先从现金流量表提取 Purchases / Additions of Property and Equipment；若使用公司管理层所称 CapEx，必须另列其定义。
- Depreciation / Amortization：记录当期折旧及其在管理层讨论中的解释。
- Demand Indicators：RPO、Backlog、订单、容量预订、需求评论等必须标注为各公司原始定义，**不得把 Microsoft RPO、Google Cloud Backlog 和 Amazon 的其他披露指标视为同一口径**。

### Gross Margin 的处理

Gross Margin 作为辅助指标记录，但不作为三家公司横向排名的唯一依据。Microsoft / Alphabet 的 Cost of Revenue 与 Amazon 的 Cost of Sales / Fulfillment / Technology and Infrastructure 分类方式并不完全相同。Amazon 的 Cost of Sales 不能直接被当作 Microsoft / Alphabet 的完整 Cost of Revenue。跨公司主比较优先使用 Operating Margin，并把各公司成本分类差异写进 Comparability Notes。

## 6. 核心假设（待证伪，不是结论）

- H1：三家公司云收入都增长，但增长速度和利润转化不相同。
- H2：AI 相关基础设施投入可能在短期提高折旧、能耗和运营成本，压低部分利润率。
- H3：RPO / Backlog / 管理层需求评论可能提示未来需求，但这些指标口径不同，不能直接跨公司比较。
- H4：高 CapEx 既可能意味着强需求与扩容，也可能提高供给过剩和资本回报风险；必须同时检查反方证据。

不得因为事先写了假设就只检索支持性材料。

## 7. 最终交付

- 三家公司、三季度的标准化指标表；
- Cloud Segment 指标及不可比说明；
- Management Commentary Timeline；
- CapEx / Depreciation / Capacity Evidence；
- Claim / Evidence / Counter-evidence 清单；
- Research Memo（含事实、计算、解释、假设与未知项分层）；
- POC 实验记录和 LangSmith Trace（运行后填写）。

## 8. 研究与运行约束

- 来源优先级：SEC Filing / XBRL → 公司 IR Earnings Release / Financial Statements → 公司官方 Earnings Call Transcript / Webcast。
- 工具默认只读；不调用交易、邮件或外部写入工具。
- 允许在数据层做只读查询和确定性计算。
- Agent 不得通过搜索当前页面而将 2025-11-01 之后才公开的事实带回历史研究。
- 若无法证明资料在 As-of 当日已经公开，则该资料不进入 Ground Truth。

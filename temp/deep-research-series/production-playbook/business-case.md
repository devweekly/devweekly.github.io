# 首期业务场景：云业务与 AI 基础设施投入分析

## 业务用途

面向投研团队、行业分析师和企业战略团队，比较大型云服务商的增长、盈利、资本投入和供需情况，帮助分析师更快完成公司跟踪和同行对标。

## 要回答的业务问题

**截至指定 As-of Date，Microsoft、Amazon 和 Alphabet 的云业务增长、AI 基础设施投入与利润表现如何变化？需求是否强于供给，产能、部署或基础设施成本是否正在影响增长和利润？**

本次使用固定历史范围，作为可重复的上线前业务演练：

- 公司：Microsoft（MSFT）、Amazon（AMZN）、Alphabet（GOOGL / GOOG）。
- 期间：2025 Q1、Q2、Q3。
- As-of：2025-11-01。
- 来源：SEC 10-Q / 10-K、公司 Investor Relations、官方 Earnings Release 和管理层电话会。
- 不使用未授权的付费数据或无法确认发布时间的第三方材料。

## 第二类业务：固定问题矩阵

当业务问题、文档集合和输出字段高度固定时，采用 Generative Grid：例如对一批公司文件统一抽取产品、客户、地区、需求、产能和资本投入字段。此类任务应使用批量处理、结构化输出、单元格缓存和失败单元格重跑，不应为每个单元格启动长流程 Agent。

首期先落地 Earnings Review 和 Peer Comparison。只有团队已经形成稳定的问题模板和字段定义后，再选择高频任务建设 Grid。

## 研究范围和结论边界

SEC Filing、公司 IR 和官方电话会可以支持对公司披露的收入、订单、产能、资本投入、利用率和管理层预期进行分析；但这些材料通常不足以单独证明整个行业的供需缺口，也未必能独立验证客户真实需求、竞争对手产能或供应链瓶颈。

因此报告应区分：
- **公司披露事实：** 公司报告的收入、订单、Backlog / RPO、产能、资本投入和管理层表述；
- **可计算指标：** 由披露数字计算的同比、利润率和资本投入变化；
- **分析判断：** 对需求、供给、部署速度和成本的解释；
- **尚待外部验证：** 行业总体供需、竞争对手产能、客户实际消耗和供应链瓶颈。

如果要对行业供需作更强判断，需要另行批准并接入具备许可的行业数据、客户或供应商资料，并说明其覆盖范围和方法。没有这些来源时，只能写“公司披露显示……”或“现有材料不足以判断……”，不能把管理层描述扩大成行业事实。

## 输出要求

### 管理层摘要

用 5–8 条结论说明：
- 哪家公司云业务增长更快；
- 增长有没有转化为经营利润；
- AI 基础设施投入是否明显增加；
- 公司披露了什么需求、订单、Backlog / RPO 和产能信号；
- 哪些指标不可直接比较；
- 最重要的风险和待跟踪事项。

### 财务对比表

每个数字必须附带：
- 公司 / 分部；
- 报告期间和期末日；
- 金额、单位和币种；
- GAAP / Non-GAAP 或公司自定义口径；
- 同比基期；
- 原始文件和表格位置；
- 是否由工具重新计算。

### 经营信号与判断

区分：
- 公司已经披露的经营事实；
- 管理层对未来的表述；
- 可由数据计算的结果；
- 分析师据此形成的判断；
- 尚无证据或存在反向证据的事项。

## 核心业务指标

跨公司主比较：
- Consolidated Revenue；
- Consolidated Operating Income；
- Consolidated Operating Margin；
- Cloud Business Revenue（按各公司自己的分部定义）；
- Cloud Segment Operating Income / Margin（有披露时）。

补充指标：
- Azure and other cloud services growth；
- Microsoft Cloud revenue / Commercial RPO；
- AWS revenue / AWS operating income；
- Google Cloud revenue / operating income / backlog；
- 现金购买物业、厂房及设备；
- 折旧和融资租赁新增资产（需统一口径后才能比较）。

## 必须保留的口径差异

1. Microsoft Cloud、Azure and other cloud services 与 Intelligent Cloud 不是同一个指标。
2. AWS 是 Amazon 的单独报告分部；Amazon 的成本分类与 Microsoft / Alphabet 不同。
3. Google Cloud 包含 GCP、Google Workspace 等业务。
4. Microsoft Commercial RPO 与 Google Cloud Backlog 的定义不同，不能直接按数值排序。
5. 各家公司对资本开支的管理层口径与现金流量表现金购买 PPE 可能不同。
6. Amazon 2025 Q3 的特殊费用和 Alphabet 2025 Q3 的 EC fine 必须单独解释，不能错误归因到云业务。

## 验收交付

- 每个关键数字可回到公司披露或 SEC 文件；
- 同一公司跨期计算可复算；
- 公司间不可比项目有明确说明；
- 管理层表述与数字能够互相对照；
- 不支持的结论被标记为待核实；
- 报告可被分析师修改、审阅和用于后续跟踪。

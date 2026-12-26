# 金融指标字典与同行可比规则

本字典定义首期 Earnings Review 和 Peer Comparison 使用的指标语义。它刻意区分“通用财务指标”和“公司自定义经营 KPI”。相似名称不代表相同定义。

正式运行时应为每个指标分配稳定 metric_id 和 definition_version。具体公司 / 分部的原始字段映射必须从对应的 Filing、XBRL 或公司披露中核验，不能把本文档当成已验证的字段映射表。

## 1. 通用指标

| metric_id | 指标 | 类型 / 公式 | 必须保留 | 默认可比性 |
|---|---|---|---|---|
| `revenue_consolidated` | 合并收入 | 公司披露收入；不自行拼接分部值 | 主体、期间、币种、GAAP basis、原始 Tag | 同一主体跨期通常可比；跨公司需统一期间和币种 |
| `operating_income_consolidated` | 合并营业利润 | 公司披露 Operating Income | 主体、期间、币种、GAAP basis、非经常项目 | 同主体跨期可比；跨公司需检查分类 |
| `operating_margin_consolidated` | 合并营业利润率 | Operating Income / Revenue | 分子、分母 Fact ID、公式、精度 | 仅当分子分母范围一致时可比 |
| `segment_revenue_reported` | 分部收入 | 公司披露的特定分部收入 | segment_id、segment_definition_version、来源 | 仅在业务范围和定义相近时比较 |
| `segment_operating_income_reported` | 分部营业利润 | 公司披露的分部营业利润 | segment_id、费用分配口径、来源 | 需检查分部成本和分摊口径 |
| `segment_operating_margin` | 分部营业利润率 | Segment Operating Income / Segment Revenue | 对应分部的分子、分母和定义版本 | 同一分部定义下可比；跨公司通常需注释 |
| `revenue_growth_yoy` | 收入同比 | 本期可比期间收入 / 上年同期收入 - 1 | 两期 Fact、期间、币种、basis | 期间必须匹配；汇率影响应单独说明 |
| `cash_ppe_purchases` | 现金购买 PPE | 现金流量表中购买物业、厂房及设备的现金支出 | 现金流量表原始项目、期间、正负号规则 | 比管理层 CapEx 口径更接近，但仍需检查分类 |
| `capex_growth_same_company_basis` | 同公司同定义 CapEx / PPE 支出同比 | 同一公司、同一现金或公司定义口径下的本期 / 上年同期 - 1 | source basis、输入 Fact、币种、期间及是否包含租赁 / 非现金增添 | 只允许同公司、同定义时间序列；不得用来统一排名跨公司 CapEx |
| `depreciation_and_amortization` | 折旧与摊销 | 公司披露的折旧与摊销 | Fact、期间、范围和合并 / 分部口径 | 跨公司需检查分类和资产范围 |
| `operating_cash_flow` | 经营活动现金流 | 现金流量表经营活动净现金流 | 报表项目、期间、币种 | 同主体跨期可比；跨公司需谨慎 |
| `free_cash_flow_company_defined` | 公司定义的自由现金流 | 必须采用该公司明确披露的公式 | 定义版本、所有输入 Fact | 默认不跨公司直接排名 |

## 2. 公司自定义经营 KPI

以下指标必须保存原始定义和来源，不自动映射成通用财务指标：

| metric_id | 公司披露指标 | 需保留的定义信息 | 默认处理 |
|---|---|---|---|
| `microsoft_cloud_revenue` | Microsoft Cloud Revenue | 所包含的产品 / 服务范围、公司定义和期间 | 可做 Microsoft 内部趋势，不等同 Azure 收入 |
| `azure_other_cloud_growth` | Azure and other cloud services growth | 增长率口径、恒定汇率与否、披露范围 | 作为公司披露 KPI 单独呈现 |
| `aws_revenue` | AWS Net Sales / Revenue | 报告分部定义和期间 | 与其他公司云分部并列时注明业务范围 |
| `google_cloud_revenue` | Google Cloud Revenue | Google Cloud 分部范围和重分类情况 | 与其他公司云分部并列时注明业务范围 |
| `microsoft_commercial_rpo` | Microsoft Commercial RPO | Remaining Performance Obligations 定义、披露范围和时间 | 不直接等同其他公司的 Backlog |
| `google_cloud_backlog` | Google Cloud Backlog | 公司定义、合同范围、时间和披露口径 | 不直接等同 Microsoft RPO |
| `company_management_capex` | 管理层 CapEx | 是否包括融资租赁、非现金新增、购置承诺等 | 必须按公司定义保存，不替代 cash_ppe_purchases |

## 3. 云业务同行比较的边界

| 公司 / 指标 | 原始披露范围 | 可以做什么 | 不可以做什么 |
|---|---|---|---|
| Microsoft Cloud | 公司定义的 Microsoft Cloud 组合 | Microsoft 内部趋势 | 当作 Azure 单独收入 |
| Azure and other cloud services | Azure 及其他云服务增长指标 | 展示管理层披露的增长信号 | 与其他公司未经调整的收入增长率视为同口径 |
| Intelligent Cloud | Microsoft 报告分部 | 分部收入 / 利润趋势 | 与 Microsoft Cloud 混用 |
| AWS | Amazon 报告分部 | 收入、营业利润和利润率趋势 | 不注明业务结构就与其他云分部作严格排名 |
| Google Cloud | Alphabet 报告分部 | 收入、营业利润和利润率趋势 | 假定业务组合与 AWS 或 Azure 相同 |
| Commercial RPO / Backlog | 各公司合同或订单相关披露 | 分别呈现各自变化并解释定义 | 直接按数值大小排名 |

默认将跨公司云业务指标标为 `compare_with_notes`；RPO 与 Backlog 标为 `not_comparable`，除非业务团队完成定义映射并签署可比性说明。

## 4. 指标状态

每个指标单元必须有一个状态：

- `REPORTED`：公司或监管文件直接披露；
- `CALCULATED`：按已登记公式从原始 Fact 确定性计算；
- `ESTIMATED`：有明确估算方法，但不是披露值；
- `NOT_REPORTED`：检查了指定范围，未找到披露；
- `NOT_SEARCHED`：尚未执行所需检索；
- `SOURCE_UNAVAILABLE`：来源存在但当前不可读取；
- `NOT_COMPARABLE`：指标定义、范围或期间不适合直接比较。

NULL 不代表零。只有原始来源明确披露数值为 0，才存储数值零。

## 5. 计算与版本规则

- metric_id 必须稳定；定义变化时提升 definition_version，不得复写历史计算。
- 每个 CALCULATED 值必须关联 Metric Trace 和所有 input_fact_ids。
- 先核对分子 / 分母范围，再计算利润率。
- 同比只比较相同长度、相同财年位置和相同指标定义的期间。
- 对 52 / 53 周财年、财年结束月不同和分部重分类，必须添加 comparability_notes。
- 币种转换单独保存汇率来源、日期和公式，不能覆盖原币值。
- 每份同行报告必须输出可比 / 附条件可比 / 不可比说明。

相关定义：[财务数据契约](./data-contracts.md)；时间规则：[As-of 与期间语义](./as-of-and-period-rules.md)。

# Snowflake Finance Workshop

所有实验统一放在此目录，围绕公开金融数据与可持续数据构建。除 Python 中用于说明 min/max 机制的少量本地模型外，Snowflake 主实验不以随机生成的订单、客户或事件表作为业务数据。

## 数据集清单

| 业务域 | 开放数据源 | 实际内容 | 实战 |
|---|---|---|---|
| Security pricing | HF Data Library | 美股/ETF 1 分钟 OHLCV、ticker、Eastern timestamp、source/version | 市场价格、交易时段缺口、聚簇和实现波动率 |
| Fund reference | SEC Investment Company Series/Class | CIK、Registrant、Series ID、Class ID、名称、ticker、组织类型 | 基金/份额类别主数据、监管 ID 关联 |
| Fund accounting | SEC Form N-PORT | One record per accession: total assets, liabilities, net assets, report/filing dates, subtype | NAV bridge、as-filed/amendment 处理和基金净资产快照 |
| Fund holdings | SEC Form N-PORT | One record per accession + holding: issuer, CUSIP/ISIN/ticker identifiers, asset category, fair-value level, reported value and % of NAV | 持仓集中度、发行人暴露和公允价值层级 |
| Fund monthly returns | SEC Form N-PORT | One record per accession + monthly-return ID, class ID and three reported monthly-return fields | share-class 回报披露；与 NAV 分开建模，防止 join fan-out |
| Interest-rate pricing | U.S. Treasury Daily Par Yield Curve | 每个交易日的多期限国债 par yields | 曲线斜率、期限利差和利率环境 |
| Country ESG | World Bank ESG source 75 + WGI source 3 | 国家 × 年份 × 指标的 E/S/G 与治理观察 | 国家 ESG 趋势、缺失率和宏观风险上下文 |
| Facility emissions | US EPA GHGRP | 设施、行业、报告年度的温室气体申报及 parent-company 交叉表 | 设施排放聚合、公司归属和跨系统匹配 |

## 口径限制

- **SEC N-PORT 不是基金管理人的总账，也不是每日 NAV ledger。** 它是美国注册基金的月度组合与财务监管申报，按季度向公众发布。它提供基金层资产、负债、净资产以及持仓价值等内容，但不提供完整交易流水、费用应计明细、TA 份额流水和每日正式 NAV。必须保留 accession number、filing date、report date，不能把后来提交的 amendment 覆盖早期 as-filed 事实。
- **SEC Series/Class 不是完整商业产品主数据。** Class ticker 非必填；申报人维护的名称可能不统一；部分 closed-end funds / UIT 不完整。
- **Treasury par yield 不是某只债券的可成交 clean/dirty price。** 它是由近期国债报价推导的标准期限 par-yield curve。
- **World Bank ESG 是国家级指标，不是公司 ESG rating。** WGI 六项治理估计单独标记 source 3，不与 source 75 混为同一评级。
- **EPA GHGRP 是设施级温室气体申报。** 适用规则和报告门槛意味着没有记录不等于零排放；母公司 crosswalk 是申报披露的归属关系，不等于最终上市公司控制关系。
- HF Data Library 的 IEX 行情成交量不代表全美 consolidated tape；需保留 SOURCE 字段，且不要把它直接当成无幸存者偏差的全市场回测数据。

## 下载和运行

~~~bash
cd temp/snowflake-finance-workshop
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -r requirements.txt
~~~

先下载现有分钟行情：

~~~bash
python download_market_data.py --versions clean --start 2023-01-01
~~~

SEC 下载要求真实的联系型 User-Agent：

~~~bash
export SEC_USER_AGENT="Your Research Application contact@your-domain.example"
python download_open_financial_data.py --start-year 2023 --end-year 2026
~~~

脚本会自动从 SEC 页面发现最新可下载的 N-PORT quarter ZIP，单季文件通常数百 MiB。SEC N-PORT 的 Fund NAV、Holdings 和 Monthly Returns 分别输出，不能合并到同一张 accession 粒度表。也可以指定某季度，例如 \`--nport-quarter 2026q2\`。若要先拿其他领域的小型数据集，可执行 \`--skip-nport\`。

数据输出：
- \`data/raw/\`：SEC N-PORT ZIP、SEC Series/Class CSV、EPA 原始工作簿。
- \`data/curated/\`：N-PORT fund accounting、holdings、Series/Class、Treasury curve、World Bank ESG、EPA 设施/母公司 Parquet，以及含 SHA-256 的 manifest。
- \`data/\` 全部在 .gitignore 下，不会提交原始数据和 credentials。

## 下载产物

`download_open_financial_data.py` 在 `data/curated/` 生成以下 Parquet：

- `sec_fund_accounting_<quarter>.parquet`：一行一个 SEC accession。
- `sec_fund_holdings_<quarter>.parquet`：一行一个 accession + holding；IDENTIFIERS 已先聚合到 holding grain。
- `sec_fund_monthly_returns_<quarter>.parquet`：一行一个 accession + monthly-return ID，和 NAV 分开。
- `sec_fund_series_class.parquet`：基金 Series/Class reference snapshot。
- `treasury_par_yield_curve.parquet`：date × tenor 长表。
- `worldbank_esg_indicators.parquet`：country × year × indicator × source。
- `epa_ghgrp_*.parquet`：GHGRP 汇总工作簿的每个可读取 sheet；另有 facility-parent crosswalk（若 XLSB 可解析）。
- `open_financial_data_manifest.json`：下载时间、每个来源文件的大小和 SHA-256。

N-PORT 的 accession/report_date/filing_date 均保留。月度回报没有被 join 到 NAV：一个 accession 下存在多个 monthly-return rows 时，直接 join 会把资产负债记录重复扩张。下载器在写 Parquet 前用 `validate` 和业务键重复检查验证这些事实表粒度。

## Notebook

- \`micro_partitions_workshop.ipynb\`：真实市场价格 + N-PORT 持仓数据的有序/随机物理布局、clustering 和 pruning。
- \`snowflake_architecture_workshop.ipynb\`：Fund accounting、holdings、fund reference、pricing、ESG 数据入仓、CDC、幂等重放、Time Travel、Clone、Dynamic Table。
- \`snowflake_operations_workshop.ipynb\`：基金资产负债/持仓比例、价格/国债期限利差、World Bank ESG、EPA facility emissions 的数据质量和运行分析。
- \`financial_semantic_agent_workshop.ipynb\`：跨金融领域 Semantic Views + 外部 Function-calling Agent，不调用 Cortex AI。

Notebook 继续复用 \`../snowflake-proxy-voting-poc/.env\` 的 Snowflake Connector 认证配置。Proxy Voting POC 本身保留原目录，不迁移。

## Official source links

- SEC N-PORT scope, file/table definitions: https://www.sec.gov/files/nport_readme.pdf
- SEC N-PORT data sets: https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets
- SEC Investment Company Series/Class: https://www.sec.gov/data-research/sec-markets-data/investment-company-series-class-information
- U.S. Treasury XML feed: https://home.treasury.gov/treasury-daily-interest-rate-xml-feed
- World Bank ESG data catalog: https://datacatalog.worldbank.org/search/dataset/0037651/environment-social-and-governance-data
- EPA GHGRP downloads: https://www.epa.gov/ghgreporting/data-sets
- HF Data Library docs: https://hfdatalibrary.com/pages/docs


## Snowflake permissions

The updated Proxy Voting POC `bootstrap.sql` grants the Builder role the schema-level privileges required for tables, streams, Semantic Views and Dynamic Tables, and grants the external Agent role USAGE on warehouse/database/schema plus SELECT/REFERENCES on future Semantic Views only.

Two administrative experiments remain opt-in:
- **Task**: before enabling `RUN_TASK_EXPERIMENT`, grant `CREATE TASK` on the target schema and `EXECUTE TASK` on the account to the Builder role. The task is created suspended and the notebook does not resume it automatically.
- **Secure Data Sharing**: creating a Share requires account-level `CREATE SHARE` permission. The recipient account identifier is configured separately; no recipient is hard-coded.

The Agent Reader role intentionally does not receive SELECT on the underlying Parquet-loaded tables, DML, CREATE, ALTER or DROP privileges.

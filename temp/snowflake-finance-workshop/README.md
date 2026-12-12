# Snowflake Finance Workshop

所有 Workshop 统一放在此目录。五份 Notebook 使用同一批公开金融数据：证券分钟价格、基金监管披露、基金身份、利率期限曲线、国家级 ESG 指标和设施排放。Snowflake 主实验不再依赖虚构订单、客户或事件表。

## 数据源与业务粒度

| 业务域 | 开放数据源 | 数据事实粒度 | 主要用途 |
|---|---|---|---|
| Security Pricing | HF Data Library | Ticker × Eastern-time minute bar | OHLCV、交易时段缺口、实现波动率、微分区和价格过滤 |
| Fund Accounting | SEC Form N-PORT | One row per accession / fund filing | 总资产、总负债、净资产、report date / filing date、as-filed amendments |
| Fund Holdings | SEC Form N-PORT | One row per accession + holding ID | Issuer、CUSIP/ISIN/ticker、asset category、fair-value level、reported value、% NAV |
| Fund Monthly Returns | SEC Form N-PORT | One row per accession + monthly-return ID | Class ID 和申报的前三个月回报字段 |
| Fund Reference | SEC Investment Company Series/Class | Class ID / Series ID | CIK、Registrant、Series、Class、optional ticker |
| Interest-rate Pricing | U.S. Treasury Daily Par Yield Curve | Observation date × tenor | 2Y/10Y spread、期限曲线与利率背景 |
| Country ESG | World Bank ESG source 75 + WGI source 3 | Country × year × indicator × source | 国家级 E/S/G 趋势和治理指标 |
| Facility emissions | U.S. EPA GHGRP | Facility × reporting year / reported parent | 设施级排放、行业暴露、报告母公司交叉关系 |

## 不能混淆的数据边界

- **SEC N-PORT 不是基金管理人的总账或每日 NAV ledger。** 它是美国注册基金的监管申报，包含基金层资产、负债、净资产和投资组合持仓，但不包含完整交易流水、费用应计明细、TA 份额流水和每日正式 NAV。
- N-PORT 的报告期、提交日、accession 和 amendment 必须分别保留。一个 Series 可以在多个 accession 中出现；不得只按 Series ID 覆盖历史报告。
- N-PORT 三张事实表分别保持自己的 grain：Fund Accounting 是 accession；Holdings 是 accession + holding ID；Monthly Returns 是 accession + monthly-return ID。月度回报不能直接 join 进 NAV 表后再 sum NAV，否则会出现 join fan-out。下载器先把 identifiers 聚合到 holding grain，并检查最终业务键。
- **SEC Series/Class 不是完整商业产品主数据。** Class ticker 可为空，名称由申报方维护；CIK / Series ID / Class ID 比 ticker 更适合做身份关联。
- **Treasury par yield 不是某只债券的可成交 clean/dirty price。** 它是标准期限的基准收益率曲线。
- **World Bank ESG 是国家级指标，不是企业 ESG rating。** Source 75 的 ESG 指标与 Source 3 的 Worldwide Governance Indicators 分别标记，不能合成未经定义的统一 ESG score。
- **EPA GHGRP 是设施级温室气体申报。** 数据适用报告门槛；没有记录不等于零排放。Parent-company crosswalk 是申报关联，不等同于上市公司的最终控制关系。
- HF Data Library 的 IEX 成交量不代表全美 consolidated tape。保留每根 bar 的 SOURCE 和 DATA_VERSION，不能把它直接当作全市场成交量或无幸存者偏差的 point-in-time 回测数据。
- 行情中的 Close × Volume 是 notional proxy，不是逐笔成交额或真实 VWAP。日收益和完整日内实现波动率只在该交易日数据完整后可得。

## 快速开始

创建环境：

```bash
cd temp/snowflake-finance-workshop
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

### 配置数据源密钥

在 `temp/snowflake-proxy-voting-poc/.env` 中配置 HF Data Library API Key 和 SEC User-Agent。保留该文件在本地，不要提交到 Git：

```dotenv
HF_DATA_API_KEY=<HF-Data-Library-API-Key>
SEC_USER_AGENT=Your Research Application contact@your-domain.example
```

SEC User-Agent 请填写真实的应用名称和可联系邮箱。两个 downloader 都会读取这份共享 `.env`。

### 下载证券分钟价格

```bash
python download_market_data.py --versions clean --start 2023-01-01
```

默认标的包括 AAPL、MSFT、NVDA、AMZN、META、JPM、GS、SPY、QQQ、TLT。

### 下载基金会计、基金身份、利率和 ESG 数据

```bash
python download_open_financial_data.py --start-year 2023 --treasury-start-year 1990 --end-year 2026
```

脚本将：
1. 从 SEC 官方页面自动发现最新发布的 N-PORT quarter ZIP，拆出 Fund Accounting、Holdings 和 Monthly Returns 三张 Parquet。
2. 下载 SEC Investment Company Series/Class CSV。
3. 从 U.S. Treasury XML feed 拉取每日 par-yield curve，默认从 1990 年开始，转换为 date × tenor 长表；Treasury 窗口通过 `--treasury-start-year` 独立控制。
4. 从 World Bank ESG source 75 拉取指标目录与国家观察，并补充 source 3 的六项 WGI governance estimates。
5. 下载 EPA 2023 GHGRP 汇总工作簿和 facility-parent-company crosswalk；所有可读 sheet 分别写入 Parquet。
6. 生成 `data/curated/open_financial_data_manifest.json`，记录下载时间、文件大小和 SHA-256。

Treasury 历史曲线可追溯至 1990 年；默认抓取该年以来的每日 par-yield curve。World Bank ESG 默认只拉取 2023 年起的指标观察，避免不必要的全量历史请求。N-PORT 单季 ZIP 为数百 MiB。如果先想准备较小的数据域，可跳过 N-PORT：

```bash
python download_open_financial_data.py --skip-nport
```

但 Micro-Partitions 的基金持仓对照、Architecture 的基金申报 CDC、Operations 的 Fund Accounting / Holdings 检查和 Agent 基金视图都需要实际 N-PORT 数据；完整运行前要补齐。也可以指定一个季度，例如 `--nport-quarter 2026q3`，请以 SEC 页面实际发布为准。

如需重新下载覆盖已有原始文件，使用 `--overwrite`。所有数据均放在 `data/raw/`、`data/curated/`，由 `.gitignore` 排除。

## 下载产物

- `sec_fund_accounting_<quarter>.parquet`：一行一个 SEC accession。
- `sec_fund_holdings_<quarter>.parquet`：一行一个 accession + holding ID，identifier 先聚合至 holding grain。
- `sec_fund_monthly_returns_<quarter>.parquet`：一行一个 accession + monthly-return ID，与 NAV 分开。
- `sec_fund_series_class.parquet`：基金 Series/Class reference，记录实际下载时间。
- `treasury_par_yield_curve.parquet`：date × tenor 长表。
- `worldbank_esg_indicators.parquet`：country × year × indicator × source。
- `epa_ghgrp_*.parquet`：GHGRP 汇总工作簿的每个可读取 sheet；另有 facility-parent crosswalk（若 XLSB 可解析）。
- `open_financial_data_manifest.json`：来源、下载时间、每个文件大小和 SHA-256。

## Notebook 结构

| Notebook | 真实数据实战 |
|---|---|
| `micro_partitions_workshop.ipynb` | 用真实分钟行情和 N-PORT holdings 对比排序/随机布局、min/max 重叠、微分区裁剪和 Query Profile |
| `snowflake_architecture_workshop.ipynb` | 以 N-PORT NAV / Holdings 为源，演练 Time Travel、Clone、Stream、MERGE、重复投递幂等、Dynamic Table 和 Secure Data Sharing |
| `snowflake_operations_workshop.ipynb` | 检查基金资产负债桥、持仓比例、Series/Class、Treasury 曲线、World Bank ESG/WGI、EPA facility-parent 数据，并做 Query History / pruning / 成本诊断 |
| `financial_semantic_agent_workshop.ipynb` | 创建价格、基金会计、持仓、月回报、基金身份、Treasury 和 ESG Semantic Views，由外部 Function-calling Agent 执行受控查询；不使用 Cortex AI |
| `raw_stage_curate_conformed_workshop.ipynb` | 使用 Snowflake Curated Data (Free) 的 SEC XBRL 财报实做 RAW → STAGE → CURATED → CONFORMED；包括 lineage、幂等重跑、指标映射和双账号 Native Data Clean Rooms 模板协作 |

## 推荐学习顺序与实验方法

这五份 Notebook 按照从存储机制、架构能力、数据工程到业务语义的顺序组织：

1. **Micro-Partitions**：先理解写入顺序、微分区元数据、裁剪和 Query Profile 的关系。前半段的本地模型只解释 min/max 原理；后半段以 Snowflake 实际扫描证据为准。
2. **Architecture**：再通过双 Session、Time Travel、Clone、Streams、Tasks、Dynamic Tables 和 Secure Data Sharing，理解事务语义、变更处理和跨账户共享的边界。
3. **Operations**：把前两份学到的能力用于排障，练习从 Query ID、Query Profile、Warehouse Load、缓存和数据质量指标中寻找根因。
4. **Raw / Stage / Curated / Conformed**：以 SEC XBRL 财报为源，执行从外部 Share 到本地四层 Zone 的数据迁移，检查行粒度、指标映射、企业实体与幂等性；再了解如何把经过治理的 Conformed View 提供给 Data Clean Room。
5. **Semantic Agent**：最后建立 Semantic Views，并让外部 Agent 在只读、对象 allowlist 和 SQL Guard 的约束下完成实际金融查询。

每个实验单元的说明文字会交代它要解决的工程问题、所依赖的数据粒度、实验中的控制变量，以及运行后应该检查的结果。性能实验必须区分数据扫描、计算、排队和缓存；数据建模实验必须保留事实粒度、来源字段和时间语义。输出数值只是证据的一部分，读者还需要能够解释它为什么出现，以及结论可以推广到什么范围。

**运行边界：** Notebook 的代码和 JSON 结构可以做静态检查，但没有连接实际 Snowflake 账号时，不能把 SQL 单元称为已经通过在线执行。权限、Marketplace listing、Region、Edition 和 Preview 功能都应在目标账号中验证。清理实验对象前，先保留 Query ID、数据质量结果和需要的架构证据。

## Snowflake 连接与权限

所有 Notebook 复用 `../snowflake-proxy-voting-poc/.env` 中的 Snowflake Connector 参数和认证方式；每份 Notebook 使用独立 Session。Proxy Voting POC 本身不搬迁，仍位于 `temp/snowflake-proxy-voting-poc/`。

以管理员身份重新执行更新后的 `bootstrap.sql`。Builder role 有创建表、Stream、Dynamic Table 和 Semantic View 所需的 Schema 权限。Agent 使用独立 `POC_FINANCIAL_AGENT_ROLE`，只获批 Semantic Views 的 SELECT / REFERENCES，不读取底表，也没有 DDL/DML 权限。

Task 和 Secure Data Sharing 仍是显式 opt-in：
- 启用 Task 需管理员授予 Builder role `CREATE TASK` on schema 和 `EXECUTE TASK` on account；Notebook 默认不创建或 resume Task。
- 创建 Share 需账号级 `CREATE SHARE`；Consumer account identifier 需由使用者自行确认。

外部 Agent 还需要在共享 `.env` 中配置 `OPENAI_BASE_URL`、`OPENAI_API_KEY` 和 `OPENAI_MODEL`。支持托管或本地 OpenAI-compatible Function Calling endpoint，不调用 Snowflake Cortex AI。

## 官方来源

- SEC N-PORT field definitions: https://www.sec.gov/files/nport_readme.pdf
- SEC N-PORT data sets: https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets
- SEC Investment Company Series/Class: https://www.sec.gov/data-research/sec-markets-data/investment-company-series-class-information
- U.S. Treasury XML feed: https://home.treasury.gov/treasury-daily-interest-rate-xml-feed
- World Bank ESG data catalog: https://datacatalog.worldbank.org/search/dataset/0037651/environment-social-and-governance-data
- EPA GHGRP downloads: https://www.epa.gov/ghgreporting/data-sets
- HF Data Library documentation: https://hfdatalibrary.com/pages/docs


## Raw / Stage / Curated / Conformed Zone Workshop

新增的 `raw_stage_curate_conformed_workshop.ipynb` 用真实 SEC 上市公司 XBRL 财报演示四层 Zone 的数据合同、数据流转和使用目的。它不是只画架构图，而是在 Snowflake 中创建本地数据库与四个 schema，按 CIK/报告期间从 Marketplace 分享的数据抽取小范围财报事实，逐层加工并执行质量断言。

### Snowflake 免费资源

1. 在 Snowsight Marketplace Get **Snowflake Curated Data (Free)**。当前 listing global name 为 `GZTSZ290BV255`，常见导入数据库名为 `SNOWFLAKE_CURATED_DATA_FREE`、schema 为 `PUBLIC_DATA_FREE`；请以自己账号的实际名称为准。
2. Notebook 默认把 SEC 的 `SEC_REPORT_ATTRIBUTES` 作为 Financial Statements 的结构化 XBRL facts，并用 `SEC_CIK_INDEX` 做公司 reference。若你在 Marketplace 中另行导入了名为 **Snowflake Financial Statements** 的 listing，可通过 `SNOWFLAKE_FINANCIAL_STATEMENTS_DB`、`SNOWFLAKE_FINANCIAL_STATEMENTS_SCHEMA`、`SNOWFLAKE_FINANCIAL_STATEMENTS_TABLE` 指定实际对象。Notebook 不假设一个未经确认的独立数据库名。
3. Free listing 的产品页标注约一个季度（3 个月）的数据延迟，适用于 POC 和开发，不应用于要求实时或严格 point-in-time 的生产分析。SEC share 已是 provider-curated 数据，因此 Notebook 中的 RAW 是保留来源与采集元数据的本地快照，不是 SEC 原始 EDGAR 字节文件。
4. Clean Room 示例使用当前 Native Data Clean Rooms Preview SQL objects。需要两个真实 Snowflake accounts；Account B 必须用自己的私有敞口 view 替换示例来源。Notebook 不生成虚构投资组合数据。只对外开放 CONFORMED secure view，并通过模板控制 join、可返回列和小样本抑制。

连接前先在共享 `.env` 中确认 Snowflake account、user、warehouse 和认证设置。新 Notebook 默认 `ENABLE_SNOWFLAKE = False`，确认目标账号与权限后再显式打开。Marketplace 分享数据库中不创建实验表；Zone 数据都落在自有数据库 `DEVWEEKLY_FINANCE_LAKEHOUSE`（可通过环境变量改名）。


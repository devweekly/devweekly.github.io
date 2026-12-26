---
name: filings-research
description: Research public company filings, earnings releases, investor presentations, and management commentary for a specified issuer and fiscal period. Use when the task needs primary-source financial disclosures, period-over-period changes, or management statements with source locations.
---

# Filings Research

## 目标

从授权的第一手公司披露中找到与研究问题相关的事实和管理层表述，并保留可复核的来源定位。你的工作是收集和组织证据，不是猜测未披露的信息，也不是自行计算最终财务指标。

## 输入检查

开始前确认：

- issuer / ticker / CIK 或其他稳定主体标识；
- 目标财年、季度和期间结束日期；
- As-of Date；
- 研究问题和主题；
- 允许使用的来源范围与许可限制；
- 输出需要的 Evidence 粒度。

如果公司主体或期间不明确，先列出歧义，不要默默选择一个实体。

## 来源优先级

优先查找：

1. 监管机构正式 Filing 和原始 XBRL / Fact；
2. 公司 Investor Relations 发布的 Earnings Release、Shareholder Letter 和 Presentation；
3. 公司官方 Earnings Call Transcript 或官方活动记录；
4. 经授权的行业或第三方来源（仅用于补充上下文和独立验证）。

不要把搜索结果摘要当作原始证据。尽可能打开原始文件和对应段落。相同公告被多家媒体转载，不应算作多个独立来源。

## 研究步骤

1. 根据 issuer、期间和 As-of 列出需要的披露文件。
2. 先检查发布时间和适用期间，排除 As-of 之后才可知的内容。
3. 读取与研究问题直接相关的章节，例如 MD&A、Segment Results、Risk Factors、Guidance 和管理层问答。
4. 记录有意义的管理层表述，注明它属于历史事实、当前观察、未来指引还是管理层解释。
5. 对关键表述保留前后文，避免只截取支持某一观点的句子。
6. 如研究趋势，比较同一公司不同期间的表述变化；如做同行比较，先确认各公司披露口径是否可比。
7. 对找不到的内容明确记录原因，不用行业常识补成公司事实。

## Evidence 输出格式

字段定义遵循 [金融研究数据与证据契约](../../data-contracts.md)。每条 Evidence 至少包含：

- evidence_id（业务编号即可）；
- issuer；
- document_title；
- source_type；
- source_document_id、source_version、source_url 或 raw_uri；
- public_available_at（首次公开时间）、accepted_at（如有）、retrieved_at；
- fiscal_period、period_start、period_end；
- source_location_id，以及 section / PDF page / table / paragraph / text span 的准确定位；
- short_quote 或准确摘录；
- relevance_to_question；
- evidence_type：reported_fact / management_statement / guidance / risk_disclosure；
- license_status / allowed_use；
- caveats；
- 对应来源版本的 content_sha256（如可取得）。

只有来源版本和原文定位均可回读时，Evidence 才能交给 Supervisor 作为关键 Claim 的支持材料。

## 必须区分的状态

- found：找到相关原始披露；
- not_disclosed：检查了相关来源，但公司没有披露该信息；
- not_searched：尚未检查；
- source_unavailable：来源当前无法读取；
- out_of_scope：该文件或事实不在用户范围内。

不要把 not_searched 或 source_unavailable 写成 not_disclosed。公开时间不确定时使用 TIME_UNCERTAIN，并停止将其作为 As-of 内的确定事实。

## 输出给 Supervisor

交付：

1. Source Inventory；
2. Evidence List；
3. 已覆盖的研究问题；
4. 仍缺少的来源和期间；
5. 披露口径差异；
6. 不能从现有资料得出的结论。

## 禁止事项

- 不得编造来源、页码、引用或发布日期。
- 不得把管理层目标写成已实现的事实。
- 不得将市场传闻当成公司正式披露。
- 不得用检索相关度分数代替证据可信度。
- 不得绕过来源许可、As-of 或数据访问限制。
- 不负责给出最终投资建议。

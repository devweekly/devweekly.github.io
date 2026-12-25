# Anthropic / Claude 2026 官方内容归档

本目录保存 Anthropic 与 Claude 官方网站公开发布的文章、研究、工程实践、指南、论文、风险报告、System Card 和 Playbook，供本地检索、阅读和后续分析。

**归档快照：2026-12-22**

当前目录包含 **431 个正文 Markdown 文件**（另有 README.md 与 INDEX.md 两个索引文件）。

| 目录 | 文件数 | 内容 |
|---|---:|---|
| [anthropic/engineering](./anthropic/engineering) | 10 | Anthropic · Engineering |
| [anthropic/news](./anthropic/news) | 68 | Anthropic · News |
| [anthropic/research](./anthropic/research) | 157 | Anthropic · Research / Papers / Risk Reports / System Cards |
| [claude/articles](./claude/articles) | 105 | Claude · Articles / Blogs |
| [claude/guides](./claude/guides) | 91 | Claude · Guides / Playbooks |

## 来源范围

- Anthropic：`anthropic.com/news`、`anthropic.com/research`、`anthropic.com/engineering`，以及官方研究报告、风险报告和模型 System Card。
- Claude：`claude.com/resources/articles`、`claude.com/resources/guides`，包括长篇 Guide、Field Guide 和 Playbook。

## 文件格式

每个文件尽量保留官方页面正文，并在 Front Matter 中记录：

- `title`：页面标题。
- `published`：官网发布日期。
- `source`：来源站点。
- `content_type`：news、research、engineering、article、guide 或 playbook。
- `source_url`：官方原始页面 URL。
- `date_evidence`：发布日期的页面证据。
- `content_status`：`complete` 表示已抓取并归档正文；`partial` 表示正文仍不完整。
- `captured_at`：归档日期。

PDF 报告和模型 System Card 以 Markdown 形式存档，保留可提取的正文、标题和表格内容。

## 完整性说明

本次续抓已处理此前标记为 `partial` 的 110 个文件：普通网页正文与 PDF / System Card 均重新获取并回填，原文件路径和发布日期证据予以保留。后续若发现原站更新或新增页面，应按新的采集快照补充；当前索引不代表官网此后不会继续发布新内容。

完整文件清单见 [INDEX.md](./INDEX.md)。按发布日期、内容类型或关键字查找时，可以先使用仓库搜索，再通过每篇文档的 `source_url` 回到官网核对。

## 2026-12-22 续补

本次新增 6 篇 2026 年 12 月 18 日至 21 日发布的官方内容：Anthropic News 3 篇、Anthropic Research 2 篇，以及 Claude Articles 1 篇。正文均保留官方页面的 Markdown 内容，并记录发布日期证据与 `source_url`。

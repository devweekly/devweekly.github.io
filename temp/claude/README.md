# Anthropic / Claude 2026 官方内容归档

本目录保存 2026 年 Anthropic 与 Claude 官方网站公开发布的文章、研究、工程实践、指南和 Playbook，供本地检索、阅读和后续分析。

**归档快照：2026-12-18**

当前目录包含 **268 个 Markdown 文件**，按来源站点和内容类型组织：

| 目录 | 文件数 | 内容 |
|---|---:|---|
| [anthropic/engineering](./anthropic/engineering) | 5 | Anthropic · Engineering |
| [anthropic/news](./anthropic/news) | 40 | Anthropic · News |
| [anthropic/research](./anthropic/research) | 62 | Anthropic · Research |
| [claude/articles](./claude/articles) | 76 | Claude · Articles |
| [claude/guides](./claude/guides) | 85 | Claude · Guides / Playbooks |

## 来源范围

- Anthropic：`anthropic.com/news`、`anthropic.com/research`、`anthropic.com/engineering`。
- Claude：`claude.com/resources/articles`、`claude.com/resources/guides`，包括长篇 Guide、Field Guide 和 Playbook。

只按官网页面显示的发布日期归入 2026 年，不根据抓取时间或搜索引擎索引时间判断发布日期。部分长篇 Guide / Playbook 按官网页面结构拆成多个 Markdown 章节；这些章节仍保留相同的原始来源 URL。

## 文件格式

每个文件尽量保留原文，并在 Front Matter 中记录：

- `title`：页面标题。
- `published`：官网发布日期。
- `source`：来源站点。
- `content_type`：news、research、engineering、article、guide 或 playbook。
- `source_url`：官方原始页面 URL。
- `date_evidence`：发布日期的页面证据。
- `content_status`：`complete` 表示已取得页面正文；`partial` 表示页面正文可能不完整，不能当作全文引用。
- `captured_at`：归档日期。

## 阅读入口

完整文件清单见 [INDEX.md](./INDEX.md)。按发布日期、内容类型或关键字查找时，可以先使用仓库搜索，再通过每篇文档的 `source_url` 回到官网核对。

## 完整性说明

官网列表是动态页面，且会持续增加新内容。此目录记录的是 2026-12-18 的采集快照，不代表以后不会有新发布或页面修订。请留意 Front Matter 的 `content_status`：标为 `partial` 的文件仍需从官方页面补抓正文，不能因为文件已经存在就视为完整归档。

# 金融 Deep Research 业务架构图册

所有图采用 diagram-design 的 Soft Dependency Canvas 视觉规范。当前 POC 架构只有 Snowflake 数据源和 Deep Agents Runtime 必选；S3、DuckDB、Parquet、MCP、LangSmith 和独立 LangGraph 编排均为可选。HTML 是浏览器查看入口，SVG 用于 Markdown、文档和其他页面嵌入。两种格式表达相同的图形内容。

| 图 | 用途 | HTML | SVG |
|---|---|---|---|
| 业务交付流程 | 从用户需求到报告交付的岗位分工 | [打开](./business-delivery-flow.html) | [查看](./business-delivery-flow.svg) |
| Deep Agents 分工 | Supervisor、Skills、Subagents、Tools 和运行服务 | [打开](./deep-agents-team.html) | [查看](./deep-agents-team.svg) |
| 资料与证据链 | 原始来源、文件归档、财务计算和报告引用 | [打开](./evidence-data-chain.html) | [查看](./evidence-data-chain.svg) |
| 生产质量门禁 | 权限、As-of、数字、引用和人工审批 | [打开](./production-quality-gates.html) | [查看](./production-quality-gates.svg) |
| 部署与安全边界 | 企业入口、Agent 服务、数据区和外部服务 | [打开](./deployment-security-boundaries.html) | [查看](./deployment-security-boundaries.svg) |
| 任务生命周期 | 任务状态、人工介入、部分交付与失败恢复 | [打开](./task-lifecycle.html) | [查看](./task-lifecycle.svg) |
| 人工审核闭环 | 报告核对、退回修改、版本保存与发布 | [打开](./human-review-loop.html) | [查看](./human-review-loop.svg) |
| 业务上线路线 | 从单一流程到团队使用及规模扩展 | [打开](./business-rollout-roadmap.html) | [查看](./business-rollout-roadmap.svg) |
| Deep Research 工作流 | 开放式研究问题的动态检索、计算和审核 | [打开](./deep-research-workflow.html) | [查看](./deep-research-workflow.svg) |
| Generative Grid 批量处理 | 固定文档 × 问题矩阵、缓存和单元格重跑 | [打开](./generative-grid-pipeline.html) | [查看](./generative-grid-pipeline.svg) |

## 阅读顺序

1. **业务交付流程**：先看业务角色和端到端交付。
2. **Deep Research 工作流**：理解开放式问题如何动态检索和形成报告。
3. **Generative Grid 批量处理**：理解固定矩阵任务如何分块、缓存和重跑。
4. **Deep Agents 分工**：确认 Supervisor、Skills、Subagents 和 Tools 的职责。
5. **资料与证据链**：理解原始来源、结构化数据和报告工件。
6. **部署与安全边界**：确认企业访问、服务与数据边界。
7. **任务生命周期与质量门禁**：确认异常、人工介入和交付门槛。
8. **人工审核闭环**：确认报告如何退回、修订、归档和发布。
9. **业务上线路线**：按实际验收情况逐步扩大用户和场景。

## 设计约束

- 每张图只表达一件主要事情，复杂内容拆分成多张图。
- 不用装饰性节点和多余连线；每个节点都代表实际职责或业务对象。
- 连接线采用直角走线，避免跨越其他节点。
- 颜色用于区分职责和强调重点，不单独承载状态含义。
- 生产部署图表达逻辑边界，不暗示尚未确认的云厂商和基础设施配置。
- 所有图均应同时满足 HTML 可读、SVG 可独立使用和移动端局部横向滚动。

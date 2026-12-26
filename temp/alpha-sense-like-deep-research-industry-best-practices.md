---
title: "金融 Deep Research：生产架构与业务实施入口"
date: 2026-12-26
description: "历史行业分析已整理为生产业务方案；当前实施以 Deep Agents、S3、DuckDB、企业权限和业务验收为准。"
tags: [Finance, Deep Research, Production, Architecture]
---

# 金融 Deep Research：生产架构与业务实施入口

本文件此前收集了 Deep Research 产品、行业实践、研究方法选项和执行架构。随着项目目标明确为实际投研与企业分析业务，原有内容中的实验计划、完整 Method Registry / Compiler / Executor 设计和研究评估章节不再作为当前实施路线。

当前生产架构已单独整理，避免把长期可选方案误当成首期必做组件。

## 当前生产方案

**[金融 Research Workbench：S3 + DuckDB + LangChain Deep Agents 生产架构](./alpha-sense-like-financial-insights-production-architecture.md)**

该方案明确：
- LangChain Deep Agents 是主要 Agent Harness；
- LangGraph 负责底层运行状态和恢复；
- S3 保存原始资料和交付工件；
- DuckDB 提供只读财务查询和确定性计算；
- LangChain Tools / MCP 接入 SEC、公司 IR 和企业数据工具；
- LangSmith 记录运行调用、耗时、费用和错误；
- 企业身份、来源许可、As-of、数据访问和报告审批由企业系统及工具服务端控制。

## 当前业务实施入口

- [金融 Deep Research 生产落地系列](./deep-research-series/README.md)
- [生产业务手册](./deep-research-series/production-playbook/README.md)
- [生产落地 Checklist](./deep-research-series/IMPLEMENTATION-CHECKLIST.md)
- [八张生产架构图](./deep-research-series/diagrams/README.md)

## 历史内容定位

原文件可作为行业背景和设计取舍的历史参考。若其中的 Option、模型服务或多 Agent 拓扑未进入当前生产手册及 Checklist，就不代表当前需要建设。

当前决策顺序是：先让 Earnings Review 和 Peer Comparison 在受控环境中服务真实用户；根据业务使用情况再扩展其他研究工作流。不要为了完整的技术目录提前建设平台组件。

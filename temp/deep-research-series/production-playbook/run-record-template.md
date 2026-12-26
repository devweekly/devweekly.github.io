# 业务运行记录

## 任务信息

- Run ID：
- Report ID / Version：
- Run Status（QUEUED / RUNNING / NEEDS_REVIEW / PARTIAL / COMPLETED / FAILED / CANCELLED）：\n- Report Status（DRAFT / IN_REVIEW / APPROVED / PUBLISHED / ARCHIVED）：\n- Acceptance Status（PASS / PASS_WITH_ISSUES / FAIL / BLOCKED / 待验收）：
- Execution Classification（如 MANUAL_SOURCE_VERIFIED / AGENT_PIPELINE）：
- Status History：
- Interrupt Reference：
- Idempotency Key：
- Expected Version / Content SHA-256：
- 业务团队 / 分析师：
- 任务类型：
- 公司 / 主题：
- 报告期间：
- As-of Date：
- 交付格式：
- 开始时间 / 结束时间：
- 系统等待时间：
- 分析师主动工作时间（资料收集 / 核对 / 修改 / 审批）：

## 运行配置

- Deep Agents SDK Version：
- LangChain / LangGraph Version：
- Model Provider / Model ID：
- Skills：
- Subagents：
- Tools / MCP：
- source_policy_version：
- metric_dictionary_version：
- as_of_instant / timezone：
- data_snapshot_id：
- source_policy_version：
- query_schema_version：
- source_document_ids / versions：
- 数据来源版本：
- 预算上限：
- 实际 Token / API Cost：
- 工具调用次数：
- 读取文件数：
- LangSmith Trace URL：

## 交付检查

- [ ] 用户问题与范围符合要求
- [ ] 来源在许可范围内
- [ ] public_available_at <= as_of_instant 已在来源 / 数据查询层执行
- [ ] 截止日后发布的更正和重述未回填历史结果
- [ ] 关键财务数字可通过 input_fact_ids 和公式复算
- [ ] 引用可以回到原始资料
- [ ] 管理层表述与分析判断已区分
- [ ] 重要反向证据已检查
- [ ] 不可比指标有说明
- [ ] 未知和未披露项目有明确标记
- [ ] 业务负责人完成审核

## 质量与业务收益

- 关键数字抽查正确数 / 总抽查数：
- 引用抽查正确数 / 总抽查数：
- 业务覆盖情况：
- 分析师主动工作时间：
- 分析师人工修改时间：
- 与同类人工任务基线相比的时间差：
- 报告总成本（模型 / 搜索 / 数据许可分摊 / 人工复核）：
- 返工原因：
- 发现的来源 / 数据问题：
- TIME / PERIOD / DATA / EVID / METRIC 用例结果：
- Critical Claim 总数 / 全部核验数：
- 数据快照与报告版本是否固定：

## 运行结论

- 最终运行状态：
- 报告状态：
- 是否发生 interrupt / 恢复：
- 幂等写入结果 / 版本冲突：

- 是否可交付：
- 是否需要人工补充：
- 是否需要重新运行：
- 本次可复用的 Skill / Recipe 修改：
- 后续数据或工具改进：

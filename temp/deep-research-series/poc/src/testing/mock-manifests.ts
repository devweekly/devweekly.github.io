import type { MethodManifest } from "../domain/schemas.js";

export const mockFinancialTrendMethod: MethodManifest = {
  id: "analysis.financial_trend",
  version: "1.0.0",
  displayName: "财务趋势计算",
  description: "基于标准化财务事实计算收入和毛利率趋势。",
  lifecycle: "active",
  applicability: {
    taskArchetypes: ["task.financial_analysis", "task.multi_entity_comparison"],
    includeAnyKeywords: ["收入", "毛利率", "趋势"],
    excludeAnyKeywords: ["实时股价"],
  },
  inputSchemaRef: "schema.financial_trend.input.v1",
  outputSchemaRef: "schema.financial_trend.output.v1",
  requiredCapabilities: [
    { id: "tool.duckdb.query", kind: "tool", required: true },
    { id: "permission.financial_data.read", kind: "permission", required: true },
  ],
  execution: {
    mode: "code",
    timeoutMs: 30_000,
    maxConcurrency: 4,
    idempotent: true,
  },
  budget: {
    maxToolCalls: 2,
    maxTokens: 0,
    maxCostUsd: 0.02,
    maxWallTimeMs: 30_000,
  },
  failurePolicy: {
    maxAttempts: 2,
    retryableErrorCodes: ["TEMPORARY_STORAGE_ERROR"],
    onExhausted: "fail",
    fallbackMethodIds: [],
  },
  quality: {
    completionCriteria: ["所有输出指标均有单位和期间", "计算结果具有 Metric Trace"],
    validatorIds: ["validator.metric_trace", "validator.period_alignment"],
    evidenceRequired: true,
  },
};

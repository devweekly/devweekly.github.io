/**
 * 金融查询 POC：仅演示服务端参数边界和 As-of 过滤。
 * 生产环境必须从认证会话取得权限，不能使用调用方自报的 allowedIssuerIds。
 */
export function validateQuery(input, serverContext) {
  if (!input || typeof input !== "object" || Array.isArray(input)) throw new Error("INVALID_INPUT");
  if ("sql" in input || "query" in input || "table" in input) throw new Error("ARBITRARY_SQL_FORBIDDEN");
  const required = ["issuer_ids", "metric_ids", "as_of_instant", "source_policy_version", "data_snapshot_id"];
  for (const key of required) if (input[key] === undefined || input[key] === null || input[key] === "") throw new Error(`MISSING_${key.toUpperCase()}`);
  if (!Array.isArray(input.issuer_ids) || !Array.isArray(input.metric_ids)) throw new Error("INVALID_FILTER");
  if (!Number.isFinite(Date.parse(input.as_of_instant))) throw new Error("INVALID_AS_OF");
  if (!serverContext?.allowedIssuerIds || !serverContext?.allowedSnapshotIds) throw new Error("AUTH_CONTEXT_REQUIRED");
  if (input.issuer_ids.some(id => !serverContext.allowedIssuerIds.includes(id))) throw new Error("NOT_AUTHORIZED");
  if (!serverContext.allowedSnapshotIds.includes(input.data_snapshot_id)) throw new Error("SNAPSHOT_NOT_AUTHORIZED");
  return input;
}

export function executeQuery(input, serverContext, facts) {
  validateQuery(input, serverContext);
  return facts.filter(f =>
    input.issuer_ids.includes(f.issuer_id) &&
    input.metric_ids.includes(f.metric_id) &&
    f.data_snapshot_id === input.data_snapshot_id &&
    f.source_policy_version === input.source_policy_version &&
    f.public_available_at !== null &&
    f.public_available_at !== undefined &&
    Date.parse(f.public_available_at) <= Date.parse(input.as_of_instant)
  ).map(f => ({...f}));
}

export function calculateDiscreteQuarter(currentYtd, priorYtd) {
  if (!currentYtd || !priorYtd) throw new Error("MISSING_INPUT_FACT");
  const keys = ["issuer_id", "concept_id", "fiscal_year", "unit", "currency", "dimensions_key", "accounting_basis"];
  for (const key of keys) if (JSON.stringify(currentYtd[key]) !== JSON.stringify(priorYtd[key])) throw new Error("INCOMPATIBLE_YTD_FACTS");
  if (currentYtd.period_type !== "duration" || priorYtd.period_type !== "duration") throw new Error("INSTANT_NOT_DIFFERENCEABLE");
  if (currentYtd.value === null || priorYtd.value === null) throw new Error("MISSING_INPUT_VALUE");
  return currentYtd.value - priorYtd.value;
}

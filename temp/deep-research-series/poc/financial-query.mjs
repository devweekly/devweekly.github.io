/**
 * 金融查询 POC：仅演示服务端参数边界和 As-of 过滤。
 * serverContext 必须由可信服务从已认证会话和权限系统生成。
 */
const allowedKeys = new Set([
  "issuer_ids", "metric_ids", "segment_ids", "period_start", "period_end",
  "as_of_instant", "source_policy_version", "data_snapshot_id"
]);

function isDate(value) {
  return typeof value === "string" && /^\d{4}-\d{2}-\d{2}$/.test(value) && Number.isFinite(Date.parse(value));
}

function isOffsetDateTime(value) {
  return typeof value === "string" &&
    /^\d{4}-\d{2}-\d{2}T.*(?:Z|[+-]\d{2}:\d{2})$/.test(value) &&
    Number.isFinite(Date.parse(value));
}

export function validateQuery(input, serverContext) {
  if (!input || typeof input !== "object" || Array.isArray(input)) throw new Error("INVALID_INPUT");

  for (const key of Object.keys(input)) {
    if (["sql", "query", "table"].includes(key)) throw new Error("ARBITRARY_SQL_FORBIDDEN");
    if (!allowedKeys.has(key)) throw new Error("UNKNOWN_FIELD");
  }

  const required = ["issuer_ids", "metric_ids", "as_of_instant", "source_policy_version", "data_snapshot_id"];
  for (const key of required) {
    if (input[key] === undefined || input[key] === null || input[key] === "") {
      throw new Error(`MISSING_${key.toUpperCase()}`);
    }
  }

  if (!Array.isArray(input.issuer_ids) || input.issuer_ids.length === 0 ||
      !input.issuer_ids.every(v => typeof v === "string" && v.length > 0)) throw new Error("INVALID_ISSUER_FILTER");
  if (!Array.isArray(input.metric_ids) || input.metric_ids.length === 0 ||
      !input.metric_ids.every(v => typeof v === "string" && v.length > 0)) throw new Error("INVALID_METRIC_FILTER");
  if (input.segment_ids !== undefined &&
      (!Array.isArray(input.segment_ids) || !input.segment_ids.every(v => typeof v === "string" && v.length > 0))) {
    throw new Error("INVALID_SEGMENT_FILTER");
  }
  if (input.period_start !== undefined && !isDate(input.period_start)) throw new Error("INVALID_PERIOD_START");
  if (input.period_end !== undefined && !isDate(input.period_end)) throw new Error("INVALID_PERIOD_END");
  if (input.period_start && input.period_end && input.period_start > input.period_end) throw new Error("INVALID_PERIOD_RANGE");
  if (!isOffsetDateTime(input.as_of_instant)) throw new Error("INVALID_AS_OF");

  if (!serverContext?.allowedIssuerIds || !serverContext?.allowedMetricIds ||
      !serverContext?.allowedSnapshotIds || !serverContext?.allowedSourcePolicyVersions) {
    throw new Error("AUTH_CONTEXT_REQUIRED");
  }
  if (input.issuer_ids.some(id => !serverContext.allowedIssuerIds.includes(id))) throw new Error("NOT_AUTHORIZED");
  if (input.metric_ids.some(id => !serverContext.allowedMetricIds.includes(id))) throw new Error("METRIC_NOT_AUTHORIZED");
  if (!serverContext.allowedSnapshotIds.includes(input.data_snapshot_id)) throw new Error("SNAPSHOT_NOT_AUTHORIZED");
  if (!serverContext.allowedSourcePolicyVersions.includes(input.source_policy_version)) throw new Error("SOURCE_POLICY_NOT_AUTHORIZED");
  if (input.segment_ids?.length &&
      (!serverContext.allowedSegmentIds || input.segment_ids.some(id => !serverContext.allowedSegmentIds.includes(id)))) {
    throw new Error("SEGMENT_NOT_AUTHORIZED");
  }
  return input;
}

export function executeQuery(input, serverContext, facts) {
  validateQuery(input, serverContext);
  return facts.filter(f => {
    if (!input.issuer_ids.includes(f.issuer_id) || !input.metric_ids.includes(f.metric_id)) return false;
    if (input.segment_ids?.length && !input.segment_ids.includes(f.segment_id)) return false;
    if (f.data_snapshot_id !== input.data_snapshot_id ||
        f.source_policy_version !== input.source_policy_version) return false;
    if (!f.public_available_at || !isOffsetDateTime(f.public_available_at) ||
        Date.parse(f.public_available_at) > Date.parse(input.as_of_instant)) return false;
    if (input.period_start && (!f.period_start || f.period_start < input.period_start)) return false;
    if (input.period_end && (!f.period_end || f.period_end > input.period_end)) return false;
    return true;
  }).map(f => ({...f}));
}

export function calculateDiscreteQuarter(currentYtd, priorYtd) {
  if (!currentYtd || !priorYtd) throw new Error("MISSING_INPUT_FACT");
  const keys = ["issuer_id", "concept_id", "fiscal_year", "unit", "currency", "dimensions_key", "accounting_basis"];
  for (const key of keys) {
    if (JSON.stringify(currentYtd[key]) !== JSON.stringify(priorYtd[key])) throw new Error("INCOMPATIBLE_YTD_FACTS");
  }
  if (currentYtd.period_type !== "duration" || priorYtd.period_type !== "duration") throw new Error("INSTANT_NOT_DIFFERENCEABLE");
  if (currentYtd.value === null || priorYtd.value === null ||
      !Number.isFinite(currentYtd.value) || !Number.isFinite(priorYtd.value)) {
    throw new Error("MISSING_INPUT_VALUE");
  }
  return currentYtd.value - priorYtd.value;
}

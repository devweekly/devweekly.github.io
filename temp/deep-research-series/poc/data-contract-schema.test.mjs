import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";

const schema = JSON.parse(readFileSync(new URL("./data-contract.schema.json", import.meta.url), "utf8"));
const querySchema = JSON.parse(readFileSync(new URL("./query-tool.schema.json", import.meta.url), "utf8"));

test("统一数据契约包含所有核心对象", () => {
  for (const name of [
    "Issuer", "SourceDocument", "SourceLocation", "FinancialFact",
    "MetricDefinition", "MetricTrace", "Evidence", "Claim",
    "ClaimEvidenceLink", "RunManifest", "ReportArtifact", "FinancialDataQuery"
  ]) assert.ok(schema.$defs[name], `缺少 Schema 定义：${name}`);
});

test("对象 Schema 默认拒绝未定义字段", () => {
  for (const [name, definition] of Object.entries(schema.$defs)) {
    if (definition.type === "object") {
      assert.equal(definition.additionalProperties, false, `${name} 必须拒绝未定义字段`);
      assert.ok(Array.isArray(definition.required), `${name} 必须定义 required 字段`);
    }
  }
});

test("查询 Schema 只引用统一数据契约中的 FinancialDataQuery", () => {
  assert.equal(querySchema.$ref, "./data-contract.schema.json#/$defs/FinancialDataQuery");
  assert.equal(schema.$defs.FinancialDataQuery.additionalProperties, false);
});

test("Claim Evidence Link 必须且只能引用 Evidence 或 Metric Trace 之一", () => {
  assert.equal(schema.$defs.ClaimEvidenceLink.oneOf.length, 2);
});

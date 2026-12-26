import assert from "node:assert/strict";
import test from "node:test";
import { MethodRegistry } from "../src/registry/method-registry.js";
import { ResearchRequestSchema } from "../src/domain/schemas.js";
import { mockFinancialTrendMethod } from "../src/testing/mock-manifests.js";

function makeRegistry(): MethodRegistry {
  return new MethodRegistry([mockFinancialTrendMethod]);
}

test("注册表可按 ID 和版本查找 Method", () => {
  const registry = makeRegistry();
  assert.equal(
    registry.get("analysis.financial_trend", "1.0.0")?.displayName,
    "财务趋势计算",
  );
  assert.equal(registry.get("analysis.unknown"), undefined);
});

test("注册表拒绝重复的 Method ID 与版本", () => {
  const registry = makeRegistry();
  assert.throws(
    () => registry.register(mockFinancialTrendMethod),
    /Method 已注册/,
  );
});

test("注册表拒绝不完整或非法的 Manifest", () => {
  const registry = new MethodRegistry();
  assert.throws(
    () => registry.register({ ...mockFinancialTrendMethod, version: "latest" }),
  );
});

test("同一组 Method 的 Snapshot 与注册顺序无关", () => {
  const second = {
    ...mockFinancialTrendMethod,
    id: "analysis.financial_summary",
    displayName: "财务摘要",
  };
  const firstSnapshot = new MethodRegistry([
    mockFinancialTrendMethod,
    second,
  ]).createSnapshot();
  const secondSnapshot = new MethodRegistry([
    second,
    mockFinancialTrendMethod,
  ]).createSnapshot();
  assert.equal(firstSnapshot.snapshotId, secondSnapshot.snapshotId);
});

test("Snapshot 中的 Manifest 不可变", () => {
  const snapshot = makeRegistry().createSnapshot();
  assert.ok(Object.isFrozen(snapshot));
  assert.ok(Object.isFrozen(snapshot.methods));
  assert.ok(Object.isFrozen(snapshot.methods[0]));
});

test("ResearchRequest 拒绝不存在的日历日期", () => {
  const result = ResearchRequestSchema.safeParse({
    schemaVersion: "1.0",
    question: "比较收入趋势",
    asOf: "2026-02-30",
    sourcePolicyId: "source.public_filings",
    evidencePolicy: "strict",
    depth: "standard",
    autonomy: "supervised",
    budget: {
      maxToolCalls: 20,
      maxTokens: 50000,
      maxCostUsd: 2,
      maxWallTimeMs: 60000,
    },
  });
  assert.equal(result.success, false);
});

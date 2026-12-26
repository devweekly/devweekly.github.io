import { z } from "zod";

export const ResearchDepthSchema = z.enum([
  "quick",
  "standard",
  "comprehensive",
  "diligence",
]);

export const EvidencePolicySchema = z.enum([
  "strict",
  "balanced",
  "exploratory",
]);

export const AutonomySchema = z.enum([
  "plan_only",
  "supervised",
  "adaptive",
]);

export const BudgetSchema = z.object({
  maxToolCalls: z.number().int().nonnegative(),
  maxTokens: z.number().int().nonnegative(),
  maxCostUsd: z.number().finite().nonnegative(),
  maxWallTimeMs: z.number().int().positive(),
});

export const ResearchRequestSchema = z.object({
  schemaVersion: z.literal("1.0"),
  question: z.string().trim().min(1),
  entities: z.array(z.string().trim().min(1)).default([]),
  asOf: z.string()
    .regex(/^\d{4}-\d{2}-\d{2}$/)
    .refine((value: string) => {
      const parsed = new Date(value + "T00:00:00.000Z");
      return !Number.isNaN(parsed.valueOf()) && parsed.toISOString().slice(0, 10) === value;
    }, "As-of 必须是有效日历日期")
    .optional(),
  sourcePolicyId: z.string().min(1),
  evidencePolicy: EvidencePolicySchema,
  depth: ResearchDepthSchema,
  autonomy: AutonomySchema,
  outputFormats: z.array(z.enum(["markdown", "json"])).default(["markdown"]),
  budget: BudgetSchema,
});

export const CapabilityKindSchema = z.enum([
  "tool",
  "provider",
  "permission",
  "topology",
]);

export const CapabilityRequirementSchema = z.object({
  id: z.string().min(1),
  kind: CapabilityKindSchema,
  required: z.boolean().default(true),
});

export const MethodManifestSchema = z.object({
  id: z.string().regex(/^[a-z][a-z0-9]*(\.[a-z][a-z0-9_]*)+$/),
  version: z.string().regex(/^\d+\.\d+\.\d+$/),
  displayName: z.string().trim().min(1),
  description: z.string().trim().min(1),
  lifecycle: z.enum(["draft", "active", "deprecated", "disabled"]),
  applicability: z.object({
    taskArchetypes: z.array(z.string().min(1)).min(1),
    includeAnyKeywords: z.array(z.string()).default([]),
    excludeAnyKeywords: z.array(z.string()).default([]),
  }),
  inputSchemaRef: z.string().min(1),
  outputSchemaRef: z.string().min(1),
  requiredCapabilities: z.array(CapabilityRequirementSchema),
  execution: z.object({
    mode: z.enum(["code", "model", "agent", "human"]),
    timeoutMs: z.number().int().positive(),
    maxConcurrency: z.number().int().positive().default(1),
    idempotent: z.boolean(),
  }),
  budget: BudgetSchema,
  failurePolicy: z.object({
    maxAttempts: z.number().int().positive(),
    retryableErrorCodes: z.array(z.string()),
    onExhausted: z.enum(["fail", "partial", "fallback"]),
    fallbackMethodIds: z.array(z.string()).default([]),
  }),
  quality: z.object({
    completionCriteria: z.array(z.string().min(1)).min(1),
    validatorIds: z.array(z.string()),
    evidenceRequired: z.boolean(),
  }),
});

export const RouteDecisionSchema = z.object({
  routeId: z.string().min(1),
  routerVersion: z.string().min(1),
  registrySnapshotId: z.string().min(1),
  taskArchetypes: z.array(z.object({
    id: z.string().min(1),
    confidence: z.number().min(0).max(1),
  })).min(1),
  selectedRecipeId: z.string().min(1),
  selectedMethodIds: z.array(z.string().min(1)).min(1),
  topologyId: z.string().min(1),
  reason: z.string().trim().min(1),
  rejectedAlternatives: z.array(z.object({
    recipeId: z.string().min(1),
    reason: z.string().min(1),
  })),
  assumptions: z.array(z.string()),
  clarificationQuestions: z.array(z.string()),
  fallbackMethodIds: z.array(z.string()),
  approvalRequired: z.boolean(),
});

export const PlanNodeSchema = z.object({
  nodeId: z.string().min(1),
  methodId: z.string().min(1),
  methodVersion: z.string().regex(/^\d+\.\d+\.\d+$/),
  dependsOn: z.array(z.string()),
  input: z.unknown(),
  budget: BudgetSchema,
});

export const ResearchPlanSchema = z.object({
  planId: z.string().min(1),
  planVersion: z.number().int().positive(),
  registrySnapshotId: z.string().min(1),
  routeId: z.string().min(1),
  nodes: z.array(PlanNodeSchema).min(1),
  globalBudget: BudgetSchema,
  planHash: z.string().min(1),
});

export const RunStateSchema = z.enum([
  "CREATED",
  "PREFLIGHT",
  "CLARIFICATION_REQUIRED",
  "QUEUED",
  "RUNNING",
  "PAUSED",
  "CANCELLING",
  "CANCELLED",
  "NEEDS_REVIEW",
  "PARTIAL",
  "BUDGET_EXHAUSTED",
  "COMPLETED",
  "FAILED",
]);

export const NodeStateSchema = z.enum([
  "PENDING",
  "READY",
  "RUNNING",
  "WAITING_TOOL",
  "WAITING_HUMAN",
  "RETRY_WAIT",
  "SUCCEEDED",
  "PARTIAL",
  "FAILED",
  "CANCELLED",
  "SKIPPED",
]);

export const RunEventSchema = z.object({
  eventId: z.string().min(1),
  runId: z.string().min(1),
  sequence: z.number().int().positive(),
  occurredAt: z.string().datetime(),
  eventType: z.string().min(1),
  planVersion: z.number().int().positive(),
  nodeId: z.string().optional(),
  attempt: z.number().int().nonnegative().default(0),
  inputHash: z.string().optional(),
  outputArtifactIds: z.array(z.string()).default([]),
  reasonCode: z.string().optional(),
});

export type Budget = z.infer<typeof BudgetSchema>;
export type ResearchRequest = z.infer<typeof ResearchRequestSchema>;
export type CapabilityRequirement = z.infer<typeof CapabilityRequirementSchema>;
export type MethodManifest = z.infer<typeof MethodManifestSchema>;
export type RouteDecision = z.infer<typeof RouteDecisionSchema>;
export type ResearchPlan = z.infer<typeof ResearchPlanSchema>;
export type RunState = z.infer<typeof RunStateSchema>;
export type NodeState = z.infer<typeof NodeStateSchema>;
export type RunEvent = z.infer<typeof RunEventSchema>;

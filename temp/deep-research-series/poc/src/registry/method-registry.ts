import { createHash } from "node:crypto";
import {
  MethodManifestSchema,
  type MethodManifest,
} from "../domain/schemas.js";

export interface RegistrySnapshot {
  readonly snapshotId: string;
  readonly methods: readonly MethodManifest[];
}

function canonicalize(value: unknown): unknown {
  if (Array.isArray(value)) return value.map(canonicalize);
  if (value !== null && typeof value === "object") {
    return Object.fromEntries(
      Object.entries(value as Record<string, unknown>)
        .sort(([left], [right]) => left.localeCompare(right))
        .map(([key, nested]) => [key, canonicalize(nested)]),
    );
  }
  return value;
}

function deepFreeze<T>(value: T): T {
  if (value !== null && typeof value === "object" && !Object.isFrozen(value)) {
    Object.freeze(value);
    for (const nested of Object.values(value as Record<string, unknown>)) {
      deepFreeze(nested);
    }
  }
  return value;
}

function compareVersions(left: string, right: string): number {
  const a = left.split(".").map(Number);
  const b = right.split(".").map(Number);
  for (let index = 0; index < 3; index += 1) {
    const difference = (a[index] ?? 0) - (b[index] ?? 0);
    if (difference !== 0) return difference;
  }
  return 0;
}

export class MethodRegistry {
  private readonly entries = new Map<string, MethodManifest>();

  constructor(manifests: readonly unknown[] = []) {
    for (const manifest of manifests) this.register(manifest);
  }

  register(rawManifest: unknown): MethodManifest {
    const manifest = MethodManifestSchema.parse(rawManifest);
    const key = this.key(manifest.id, manifest.version);
    if (this.entries.has(key)) {
      throw new Error("Method 已注册：" + key);
    }
    const immutable = deepFreeze(structuredClone(manifest));
    this.entries.set(key, immutable);
    return immutable;
  }

  get(id: string, version?: string): MethodManifest | undefined {
    if (version !== undefined) return this.entries.get(this.key(id, version));
    return [...this.entries.values()]
      .filter((item) => item.id === id && item.lifecycle === "active")
      .sort((left, right) => compareVersions(right.version, left.version))[0];
  }

  list(options: { lifecycle?: MethodManifest["lifecycle"] } = {}): MethodManifest[] {
    return [...this.entries.values()]
      .filter((item) => options.lifecycle === undefined || item.lifecycle === options.lifecycle)
      .sort((left, right) => left.id.localeCompare(right.id)
        || compareVersions(left.version, right.version));
  }

  createSnapshot(): RegistrySnapshot {
    const methods = this.list();
    const payload = JSON.stringify(canonicalize(methods));
    const snapshotId = createHash("sha256").update(payload).digest("hex");
    return deepFreeze({ snapshotId, methods: structuredClone(methods) });
  }

  private key(id: string, version: string): string {
    return id + "@" + version;
  }
}

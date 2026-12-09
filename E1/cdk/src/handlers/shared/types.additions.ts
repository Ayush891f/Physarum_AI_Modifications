/*
 * TARGET REPOSITORY: sample-autonomous-cloud-coding-agents
 * TARGET FILE: cdk/src/handlers/shared/types.ts
 * TARGET INTERFACE: export interface CreateTaskRequest
 * INSERTION: after readonly attachments?: readonly Attachment[]; or alongside other request fields
 *
 * These fields are already present on TaskRecord. The addition is required
 * when callers submit a dependency-bearing orchestration through CreateTaskRequest.
 * After insertion, run: mise run check:types-sync
 * Mirrored additions are in:
 *   E1/cli/src/types.additions.ts
 *   E1/web/src/core/api/types.additions.ts
 */
readonly depends_on?: readonly string[];
readonly orchestration_id?: string;

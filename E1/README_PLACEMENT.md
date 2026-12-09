# E1 — Task Dependencies

This folder mirrors additions for the ABCA repository only.

## Source repository
`C:\Users\91860\Desktop\sample-autonomous-cloud-coding-agents`

## Files

- `cdk/src/handlers/shared/types.additions.ts`
  - Add fields to `CreateTaskRequest` in `cdk/src/handlers/shared/types.ts`.
  - Synchronize the mirrors in `cli/src/types.ts` and `web/src/core/api/types.ts`.

- `cdk/src/handlers/orchestration-reconciler.additions.ts`
  - Add the ready/failure logic to `cdk/src/handlers/orchestration-reconciler.ts`.
  - Add a DynamoDB conditional write for `status === 'QUEUED'` when admitting a task.

- `cdk/test/handlers/orchestration-reconciler.test.additions.ts`
  - Add these cases to `cdk/test/handlers/orchestration-reconciler.test.ts` or a focused test file under `cdk/test/handlers/`.

- `cli/src/types.additions.ts`
  - Mirror `depends_on` and `orchestration_id` after changing `CreateTaskRequest` in `cdk/src/handlers/shared/types.ts`.

- `web/src/core/api/types.additions.ts`
  - Mirror `depends_on` and `orchestration_id` after changing `CreateTaskRequest` in `cdk/src/handlers/shared/types.ts`.

Run `mise run check:types-sync` after applying E1 API field changes.

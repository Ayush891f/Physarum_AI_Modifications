// Addition tests for cdk/test/handlers/orchestration-reconciler.test.ts

// 1. Happy path:
// A COMPLETED + pr_state=merged + build_passed=true;
// B.depends_on=[A.task_id]; assert B QUEUED -> SUBMITTED.

// 2. Failure cascade:
// A FAILED/CANCELLED/TIMED_OUT; assert B and transitive descendants CANCELLED.

// 3. Double-start prevention:
// Simulate two reconcile runs. Exactly one QUEUED -> SUBMITTED conditional write wins.

// 4. Circular dependency rejection:
// Reject creation when graph traversal detects A -> B -> A. Assert HTTP 400.

// 5. Open PR or failed build:
// A COMPLETED but pr_state=open/build_passed=false. Assert B remains QUEUED.

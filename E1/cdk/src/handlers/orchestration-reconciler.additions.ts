/*
 * TARGET REPOSITORY: sample-autonomous-cloud-coding-agents
 * TARGET FILE: cdk/src/handlers/shared/orchestration-reconcile.ts
 * RELATED FILE: cdk/src/handlers/shared/orchestration-release.ts
 * EVENT OWNER: cdk/src/handlers/orchestration-reconciler.ts
 *
 * The repository already has pure graph reconciliation in orchestration-reconcile.ts
 * and conditional release in orchestration-release.ts. Add or adjust logic there;
 * do not create a second independent reconciler in orchestration-reconciler.ts.
 *
 * Required gate: COMPLETED + build_passed !== false.
 * The guide's PR-MERGED rule is stronger; it additionally requires pr_state === 'merged'
 * when PR completion is the orchestration release policy for the target deployment.
 */

/*
 * INTEGRATE HERE: cdk/src/handlers/shared/orchestration-reconcile.ts
 * In the existing TerminalOutcome interface, add pr_state to the outcome.
 * Then update isSuccess() so a child is successful for dependency gating only
 * when ALL three conditions are true:
 *   1. terminal status is COMPLETED
 *   2. build_passed is not false
 *   3. pr_state is merged
 */
export interface E1TerminalOutcomeWithPrState {
  readonly sub_issue_id: string;
  readonly status: 'COMPLETED' | 'FAILED' | 'CANCELLED' | 'TIMED_OUT';
  readonly build_passed?: boolean;
  readonly pr_state?: 'open' | 'merged' | 'closed' | 'not_found';
}

export function canStartDependentTask(
  outcome: E1TerminalOutcomeWithPrState,
): boolean {
  return outcome.status === 'COMPLETED'
    && outcome.pr_state === 'merged'
    && outcome.build_passed !== false;
}

// Ready tasks must use an UpdateCommand whose ConditionExpression requires
// #status = :queued. The loser must treat ConditionalCheckFailedException as
// an idempotent duplicate and must not start the task twice.

// If A, B, or C is FAILED/CANCELLED/TIMED_OUT, cancel dependents transitively.

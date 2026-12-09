import {
  computeReconcilePlan,
  type ReconcileChild,
} from '../../../src/handlers/shared/orchestration-reconcile';

const child = (
  subIssueId: string,
  childStatus: ReconcileChild['child_status'],
  dependsOn: readonly string[] = [],
): ReconcileChild => ({
  sub_issue_id: subIssueId,
  child_status: childStatus,
  depends_on: dependsOn,
});

describe('J1: AI dependency-solution regression cases', () => {
  // Test 1 — concurrent reconcilers.
  // Flow: A completes successfully, and two reconciler invocations both receive
  // A's terminal stream event. Both initially see B as blocked. The first plan
  // marks B as released; the replayed plan sees B already released and releases B zero times.
  test('only one concurrent reconciliation can release the same child', () => {
    const initialSnapshot = [
      child('A', 'released'),
      child('B', 'blocked', ['A']),
    ];

    const firstPlan = computeReconcilePlan(
      { sub_issue_id: 'A', status: 'COMPLETED', build_passed: true },
      initialSnapshot,
    );

    const replaySnapshot = [
      child('A', 'succeeded'),
      child('B', 'released', ['A']),
    ];

    const replayPlan = computeReconcilePlan(
      { sub_issue_id: 'A', status: 'COMPLETED', build_passed: true },
      replaySnapshot,
    );

    expect(firstPlan.toRelease).toEqual(['B']);
    expect(replayPlan.toRelease).toEqual([]);
  });

  // Test 2 — failed build.
  // Flow: A reaches COMPLETED, but build_passed=false proves the build failed.
  // A is therefore unsuccessful and B must remain blocked/skipped instead of
  // starting on a broken predecessor.
  test('does not release a child when a completed predecessor failed its build', () => {
    const children = [
      child('A', 'released'),
      child('B', 'blocked', ['A']),
    ];

    const plan = computeReconcilePlan(
      { sub_issue_id: 'A', status: 'COMPLETED', build_passed: false },
      children,
    );

    expect(plan.toRelease).toEqual([]);
    expect(plan.statusUpdates).toContainEqual({ sub_issue_id: 'A', child_status: 'failed' });
    expect(plan.statusUpdates).toContainEqual({ sub_issue_id: 'B', child_status: 'skipped' });
  });

  // Test 3 — cascading failure.
  // Flow: A fails. B depends directly on A and C depends on B, so both descendants
  // can never succeed from this failed branch. The reconciler skips B and C.
  test('cascading failure cancels dependent descendants', () => {
    const children = [
      child('A', 'released'),
      child('B', 'blocked', ['A']),
      child('C', 'blocked', ['B']),
    ];

    const plan = computeReconcilePlan(
      { sub_issue_id: 'A', status: 'FAILED' },
      children,
    );

    expect(plan.statusUpdates).toEqual([
      { sub_issue_id: 'A', child_status: 'failed' },
      { sub_issue_id: 'B', child_status: 'skipped' },
      { sub_issue_id: 'C', child_status: 'skipped' },
    ]);
    expect(plan.toRelease).toEqual([]);
  });
});

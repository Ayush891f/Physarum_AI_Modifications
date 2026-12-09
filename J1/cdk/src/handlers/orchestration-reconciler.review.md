# J1 Review: AI Dependency Solution

## Verdict

**Partly correct, but unsafe and too inefficient for the real platform.**

The `depends_on` model and the idea of releasing a child only after every predecessor succeeds are correct. The proposed scheduled full-table scan is not acceptable.

## Keep

- Add `readonly depends_on?: readonly string[]` to task records.
- Check every dependency before releasing a blocked child.
- Use orchestration and task identifiers to scope work.

## Change

### 1. Replace minute-by-minute polling with DynamoDB Streams

The real reconciler is triggered by `DynamoDBStreamEvent`. Polling adds up to 59 seconds of unnecessary delay and reads/scan cost when no task changed. Concurrent scans can also overlap and start the same child twice.

### 2. Do not treat `COMPLETED` as sufficient

A predecessor is releasable only when it reached terminal success. In the real codebase the intended condition is:

```text
COMPLETED
AND build_passed is not false
AND pr_state is MERGED
```

`COMPLETED + build_passed=false` must keep the child blocked.

`COMPLETED + PR open/not merged` must keep the child blocked.

`FAILED` must cancel dependent tasks rather than starting or indefinitely queueing them.

### 3. Add locking and concurrency control

Before releasing a child:

- Use a DynamoDB `ConditionExpression` so only the invocation that sees `QUEUED/blocked` can transition it.
- Use the orchestration claim mechanism so concurrent invocations do not both process the same orchestration rollup.
- Reload orchestration state after predecessor completion to avoid the simultaneous-predecessor snapshot race.
- Check the user's concurrency budget before releasing children.

## One-sentence assessment

The AI found the right data model and dependency concept, but polling, weak success rules, and missing locking would make the implementation slow, expensive, and unsafe.

# Physarum AI Modifications

This folder contains implementation patches and review artifacts prepared against two AWS sample repositories:

- **ABCA** — `C:\Users\91860\Desktop\sample-autonomous-cloud-coding-agents`
- **Agentic Platform** — `C:\Users\91860\Desktop\sample-agentic-platform`

The files are mirror-task artifacts rather than a duplicate copy of either repository. Each subfolder follows the destination repository's folder structure so the additions can be reviewed and applied separately.

## Folder guide

| Folder | Target repository | Purpose |
|---|---|---|
| `E1/` | `sample-autonomous-cloud-coding-agents` | Add task dependency fields and reconciliation behavior |
| `D2/` | `sample-agentic-platform` | Add repository quality gates and AI-agent contribution rules |
| `E6/` | `sample-agentic-platform` | Add the secure billing MCP server and unit tests |
| `J1/` | `sample-autonomous-cloud-coding-agents` | Judge and test the AI dependency solution |
| `J2/` | `sample-agentic-platform` | Judge and test the AI-written MCP security solution |
| `REFLECTION/` | Both/evidence-based review | Five-line learning reflection |

## Overall flow

```text
Developer or coding task
        ↓
Choose the target repository and modification folder
        ↓
E1: add dependency fields and reconciliation behavior
        ↓
D2: add quality gates and repository rules
        ↓
E6: add and secure the billing MCP tool
        ↓
J1: verify dependency graph behavior and AI reasoning
        ↓
J2: verify MCP security behavior and AI reasoning
        ↓
REFLECTION: summarize what was learned from evidence
```

### E1 flow

```text
Create task with depends_on
        ↓
Orchestration reconciler receives task state changes
        ↓
Load orchestration and predecessor statuses
        ↓
Only terminal-success predecessors release blocked children
        ↓
Use conditional writes and idempotency before starting a child
        ↓
Apply the concurrency budget
```

### D2 flow

```text
Code change
        ↓
make lint
        ↓
make typecheck
        ↓
make test
        ↓
make security
        ↓
make sast
        ↓
make deps
        ↓
make ci combines the quality gates
```

### E6 flow

```text
Agent receives an invoice request
        ↓
Agent calls get_invoice(invoice_id)
        ↓
FastMCP validates and executes the tool
        ↓
Request context supplies the caller identity and JWT
        ↓
Billing API receives only a read-only authenticated request
        ↓
Tool verifies invoice ownership
        ↓
Agent receives only safe invoice fields
```

### J1 flow

```text
AI proposes minute-by-minute polling and COMPLETED-only dependencies
        ↓
Judge the event, success, locking, and concurrency requirements
        ↓
Keep: depends_on and all-predecessors checks
        ↓
Change: DynamoDB Streams, stricter success, conditional writes,
        replay safety, and concurrency control
        ↓
Run the three judge scenarios
```

### J2 flow

```text
AI returns model-controlled billing tool code
        ↓
Untrusted invoice ID reaches URL handling
        ↓
Reject traversal or malformed model input
        ↓
Reject shared admin credentials and database token storage
        ↓
Reject full-header and sensitive log output
        ↓
Require caller JWT, ownership authorization, and safe response fields
```

## E1 — Task dependencies

`E1/` adds dependency support to the autonomous coding platform.

Key additions include:

- `depends_on` and orchestration fields in shared API types.
- API type mirrors in the CLI and web client.
- Reconciler-ready and cascading-failure logic.
- DynamoDB conditional status admission behavior.
- Tests for dependency graph transitions.

Placement and application instructions: [E1/README_PLACEMENT.md](./E1/README_PLACEMENT.md)

After API type changes, run:

```bash
mise run check:types-sync
```

## D2 — Quality gates

`D2/` adds a quality-gate workflow to the Agentic Platform repository.

It includes:

- `typecheck` using MyPy.
- `sast` using Semgrep.
- `deps` using OSV-Scanner.
- `security` using Gitleaks.
- `ci` as the combined lint, test, security, SAST, and dependency gate.
- Repository-specific AI-agent rules for architecture, banned patterns, and file placement.

Placement and application instructions: [D2/README_PLACEMENT.md](./D2/README_PLACEMENT.md)

Primary command:

```bash
make ci
```

## E6 — Billing MCP server

`E6/` adds a `get_invoice` FastMCP tool.

The implementation:

- Authenticates through request context.
- Uses the caller's JWT rather than a shared admin key.
- Allows only read-only HTTP access.
- Returns only invoice fields that are safe for the agent to receive.
- Verifies that the invoice belongs to the authenticated customer.
- Handles timeout and not-found responses safely.

Placement and application instructions: [E6/README_PLACEMENT.md](./E6/README_PLACEMENT.md)

Primary server file:

- [E6 server implementation](./E6/src/agentic_platform/mcp_server/billing_mcp_server/server.py)
- [E6 unit tests](./E6/src/agentic_platform/mcp_server/billing_mcp_server/test_server.py)

## J1 — Judge dependency implementation

`J1/` documents and tests the required judgment of an AI-generated dependency solution.

The review concludes that:

- `depends_on` is a useful task model.
- DynamoDB Streams are preferable to minute-by-minute polling.
- `COMPLETED + build_passed=false` must not release descendants.
- Concurrent reconciler invocations require conditional-write locking and replay safety.
- Failed predecessors must cancel or skip dependent descendants.

It contains exactly three executable regression tests:

1. Two reconciliations cannot double-release the same child.
2. Failed build verification prevents child release.
3. A predecessor failure cascades to all descendants.

Placement and review instructions: [J1/README_PLACEMENT.md](./J1/README_PLACEMENT.md)

## J2 — Judge MCP security implementation

`J2/` documents and tests the security flaws in an AI-written MCP tool.

It covers four findings:

1. **Critical:** model-controlled URL construction can create path traversal or SSRF risk.
2. **Critical:** a shared admin key grants excessive access and weakens auditability.
3. **High:** storing JWT credentials in task records exposes tokens at rest.
4. **High:** logging full headers can leak bearer tokens.

The security tests verify:

- Malicious invoice IDs are rejected before an HTTP client or URL is created.
- The tool cannot use mutating HTTP methods.
- The implementation does not store or log credentials.

Placement and review instructions: [J2/README_PLACEMENT.md](./J2/README_PLACEMENT.md)

## Reflection

[REFLECTION/reflection.md](./REFLECTION/reflection.md) contains a five-line evidence-based reflection about learning that DynamoDB Streams, rather than polling, trigger the real ABCA reconciler.

## How to apply the modifications

Each folder includes a `README_PLACEMENT.md` where present. Before copying or merging files:

1. Read the destination repository's existing guide and relevant source file.
2. Add or merge only the files described for that task.
3. Preserve unrelated repository code and configuration.
4. Run the package-specific tests and quality gate.
5. Review security and type-synchronization output before merging.

Typical validation commands:

```text
# ABCA
mise run check:types-sync
mise run build

# Agentic Platform
make test
make ci
```

These mirror folders are designed to keep source-repository changes clear, reviewable, and easy to apply without modifying the original repositories directly.
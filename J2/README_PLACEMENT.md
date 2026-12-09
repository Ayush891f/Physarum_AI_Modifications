# J2 — Judge the MCP Security Solution

This folder contains the required security review of the AI-written invoice MCP tool.

## Source repository
`C:\Users\91860\Desktop\sample-agentic-platform`

## Destination files

- `src/agentic_platform/mcp_server/billing_mcp_server/server.review.md` — severity-ranked defects and fixes.
- `tests/unit/mcp_server/billing_mcp_server/test_server.security.additions.py` — security regression tests.

## Required verdict

Reject the proposed implementation. The URL must be constructed from a fixed allowlisted base and a validated ID, the caller's JWT must be propagated, tokens must never be persisted, and logs must contain no credentials or full headers.

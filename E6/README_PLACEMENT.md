# E6 — Billing MCP Tool

This folder mirrors a new MCP service for the Agentic Platform repository only.

## Source repository
`C:\Users\91860\Desktop\sample-agentic-platform`

## Destination paths

- `src/agentic_platform/mcp_server/billing_mcp_server/server.py` — new FastMCP server and `get_invoice` tool.
- `src/agentic_platform/mcp_server/billing_mcp_server/Dockerfile` — new container definition.
- `src/agentic_platform/mcp_server/billing_mcp_server/requirements.txt` — new MCP dependencies.
- `src/agentic_platform/mcp_server/billing_mcp_server/test_server.py` — new unit tests.

The server must use the pinned repository APIs:

- `agentic_platform.core.context.request_context.get_auth_context`
- `agentic_platform.core.context.request_context.get_auth_token`
- `AgenticPlatformAuth.type == "user"` and `auth.user.user_id`

It must propagate the caller JWT, allow only HTTP GET, verify invoice ownership, and return only the five safe fields required by the teaching guide.

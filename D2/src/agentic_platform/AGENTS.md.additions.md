# Agentic Platform — Part 2 Agent Rules

## Commands
- After code changes: `make test`
- After every commit: `make security`
- Before PR: `make ci`

## Architecture rules
- Use server.py -> controller -> agent or the existing service-controller pattern.
- Agents must use gateway clients for LLM and database access.
- Authentication belongs in middleware and request context, never in agent code.

## Banned patterns
- Never store AWS credentials in agent code or config files.
- Never call `boto3.client()` directly; use a platform gateway or AWS-session pattern.
- Never return raw upstream API responses; extract only required safe fields.
- Never hardcode model IDs; use environment variables or central model configuration.
- Never silently mask exceptions as successful results.

## File sync
- A new gateway client belongs under `src/agentic_platform/core/client/`.
- Run `make typecheck` after model or schema changes.

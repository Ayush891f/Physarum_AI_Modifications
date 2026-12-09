# J2 Review: MCP Invoice Tool Security

## 1. CRITICAL — Model-controlled URL construction

Concatenating model input into a URL creates path traversal and SSRF risk. Validate `invoice_id` against the application's exact format before constructing a request. For this platform, a typed HTTP client or SDK should receive a fixed billing base URL plus the validated path segment. Preserve ownership checks even if the upstream API or gateway is misconfigured.

Recommended:

```python
if not re.fullmatch(r"INV-\d{4}-\d{4}", invoice_id):
    raise ValueError("Invalid invoice_id format")
```

For the actual invoice server, preserve a fixed `BILLING_API_URL` and HTTP GET only.

## 2. CRITICAL — Shared admin key

An API key in `.env` with shared admin privileges removes user identity and loses per-user auditability. It also grants more power than the read-only tool needs, and repository or git-history leakage becomes account compromise.

Propagate the caller's short-lived JWT through request context and let the billing API authorize the invoice owner. Do not use `BILLING_ADMIN_API_KEY`.

## 3. HIGH — Storing tokens in task records

Never store `Authorization`, JWT, refresh tokens, or credentials in DynamoDB task records. They are secrets at rest, expire before the task record, and create an unnecessary compliance breach.

The task record should contain `task_id`, `user_id`, and the invoice identifier only. The JWT is available through request context for the lifetime of the request.

## 4. HIGH — Logging request headers

A full header dictionary commonly contains `Authorization: Bearer <JWT>`. It must never be logged. Logs are retained and shared through CloudWatch, aggregators, support tools, or exports.

Log only operational fields such as:

```python
{
    "invoice_id": invoice_id,
    "status_code": status_code,
    "has_auth": bool(incoming_token),
}
```

Do not log the token, full headers, or user query text. In this codebase, even `logger.info(f"Querying knowledge base with: {query}")` can disclose sensitive user content.

## Minimum fix pattern

1. User authenticates and receives a short-lived JWT.
2. Middleware places identity/token in request context.
3. The tool validates input and forwards the caller JWT.
4. The billing API performs ownership authorization.
5. The tool returns only needed fields.
6. The database stores user identity, never credentials.
7. Logs omit credentials and unnecessary sensitive content.

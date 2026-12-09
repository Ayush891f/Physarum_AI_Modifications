import inspect

import httpx
import pytest

from agentic_platform.core.context.request_context import (
    set_auth_context,
    set_auth_token,
)
from agentic_platform.core.models.auth_models import AgenticPlatformAuth, UserAuth


@pytest.mark.asyncio
@pytest.mark.parametrize("invoice_id", [
    "../admin/all-invoices",
    "../../internal-api/users",
    "@evil-server.com/data",
    "INV-1",
])
async def test_invoice_tool_rejects_invalid_model_input_before_http(monkeypatch, invoice_id):
    # Flow: model input is untrusted, so it may contain traversal, host, or
    # malformed IDs. Set up the caller context, then replace httpx.AsyncClient
    # with a guard. If validation is wrong, the guard raises instead of allowing
    # URL construction or an outbound Billing API request.
    from agentic_platform.mcp_server.billing_mcp_server.server import get_invoice

    set_auth_context(AgenticPlatformAuth.from_user(UserAuth(user_id="customer-1")))
    set_auth_token("caller-jwt")

    class BillingClientMustNotBeCreated:
        def __init__(self, *args, **kwargs):
            raise AssertionError("invalid invoice IDs must not reach the HTTP client")

    monkeypatch.setattr(httpx, "AsyncClient", BillingClientMustNotBeCreated)

    with pytest.raises(ValueError, match="Invalid invoice_id"):
        await get_invoice(invoice_id)


def test_invoice_tool_does_not_use_mutating_http_methods():
    # Flow: retrieve the function source and inspect all HTTP-style calls.
    # The invoice tool must be read-only; POST, PUT, PATCH, or DELETE would
    # allow an unintended mutation if the implementation is changed carelessly.
    from agentic_platform.mcp_server.billing_mcp_server.server import get_invoice

    source = inspect.getsource(get_invoice)
    for forbidden in (".post(", ".put(", ".patch(", ".delete("):
        assert forbidden not in source


def test_invoice_tool_does_not_store_or_log_credentials():
    # Flow: inspect the implementation for the same credential anti-patterns
    # described in J2. A JWT must remain in request context, and a failure log
    # must never contain the full headers or an admin key from repository config.
    from agentic_platform.mcp_server.billing_mcp_server.server import get_invoice

    source = inspect.getsource(get_invoice)
    assert "user_token" not in source
    assert "task_record" not in source
    assert "BILLING_ADMIN_API_KEY" not in source
    assert "Headers:" not in source
    assert "logger.info(f\"Querying knowledge base with:" not in source

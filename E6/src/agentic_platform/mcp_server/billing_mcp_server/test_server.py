"""
TARGET REPOSITORY: sample-agentic-platform
TARGET FILE: tests/unit/mcp_server/billing_mcp_server/test_server.py
NEW SERVER UNDER TEST:
  src/agentic_platform/mcp_server/billing_mcp_server/server.py

Executable outline for pytest. Configure pytest-asyncio and httpx mocks in the
repository's existing test conventions before copying this into tests/unit.
"""

import inspect

import httpx
import pytest

from agentic_platform.core.context.request_context import (
    set_auth_context,
    set_auth_token,
)
from agentic_platform.core.models.auth_models import AgenticPlatformAuth, UserAuth
from agentic_platform.mcp_server.billing_mcp_server.server import get_invoice


@pytest.fixture(autouse=True)
def caller_context():
    set_auth_context(AgenticPlatformAuth.from_user(UserAuth(user_id="customer-1")))
    set_auth_token("caller-jwt")


@pytest.mark.asyncio
async def test_get_invoice_returns_only_safe_fields(monkeypatch):
    invoice = {
        "invoice_id": "INV-1",
        "customer_id": "customer-1",
        "amount": "42.00",
        "currency": "USD",
        "status": "paid",
        "line_items": [{"description": "Hosting", "amount": "42.00"}],
        "internal_cost": "0.01",
    }

    class BillingResponse:
        status_code = 200

        def raise_for_status(self):
            return None

        def json(self):
            return invoice

    class BillingClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def get(self, url, headers):
            assert url.endswith("/invoices/INV-1")
            assert headers["Authorization"] == "Bearer caller-jwt"
            assert headers["X-Read-Only"] == "true"
            return BillingResponse()

    monkeypatch.setattr(httpx, "AsyncClient", lambda timeout: BillingClient())

    result = await get_invoice("INV-1")

    assert set(result) == {"invoice_id", "amount", "currency", "status", "line_items"}


@pytest.mark.asyncio
async def test_get_invoice_wrong_customer_returns_not_found(monkeypatch):
    set_auth_context(AgenticPlatformAuth.from_user(UserAuth(user_id="customer-1")))

    class BillingResponse:
        status_code = 200

        def raise_for_status(self):
            return None

        def json(self):
            return {"invoice_id": "INV-2", "customer_id": "customer-2"}

    class BillingClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def get(self, url, headers):
            return BillingResponse()

    monkeypatch.setattr(httpx, "AsyncClient", lambda timeout: BillingClient())

    assert await get_invoice("INV-2") == {"error": "Invoice not found"}


@pytest.mark.asyncio
async def test_get_invoice_timeout_returns_error(monkeypatch):
    class BillingClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def get(self, url, headers):
            raise httpx.TimeoutException("billing timeout")

    monkeypatch.setattr(httpx, "AsyncClient", lambda timeout: BillingClient())

    assert await get_invoice("INV-3") == {
        "error": "Billing API timed out. Please try again."
    }


def test_server_is_read_only():
    source = inspect.getsource(get_invoice)
    for forbidden in (".post(", ".put(", ".patch(", ".delete("):
        assert forbidden not in source

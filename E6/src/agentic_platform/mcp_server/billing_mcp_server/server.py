"""
TARGET REPOSITORY: sample-agentic-platform
TARGET FILE: src/agentic_platform/mcp_server/billing_mcp_server/server.py
TARGET PACKAGE: src/agentic_platform/mcp_server/billing_mcp_server/

New FastMCP server for get_invoice. It follows the pinned repository APIs:
  - agentic_platform.core.context.request_context.get_auth_context
  - agentic_platform.core.context.request_context.get_auth_token
  - AgenticPlatformAuth is a tagged union with type == "user" and auth.user
"""

import os
import sys

import httpx
from mcp.server.fastmcp import FastMCP

from agentic_platform.core.context.request_context import get_auth_context, get_auth_token


mcp = FastMCP("billing")
BILLING_API_URL = os.environ["BILLING_API_URL"]


@mcp.tool()
async def get_invoice(invoice_id: str) -> dict:
    """Retrieve an invoice owned by the authenticated customer."""
    auth = get_auth_context()
    if auth is None or auth.type != "user" or auth.user is None:
        return {"error": "Invoice not found"}

    caller_customer_id = auth.user.user_id
    incoming_token = get_auth_token()

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(
                f"{BILLING_API_URL}/invoices/{invoice_id}",
                headers={
                    "Authorization": f"Bearer {incoming_token}" if incoming_token else "",
                    "X-Read-Only": "true",
                },
            )
            response.raise_for_status()
            invoice = response.json()
    except httpx.TimeoutException:
        return {"error": "Billing API timed out. Please try again."}
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code in (403, 404):
            return {"error": "Invoice not found"}
        raise

    if invoice.get("customer_id") != caller_customer_id:
        return {"error": "Invoice not found"}

    return {
        "invoice_id": invoice["invoice_id"],
        "amount": invoice["amount"],
        "currency": invoice["currency"],
        "status": invoice["status"],
        "line_items": invoice["line_items"],
    }


if __name__ == "__main__":
    transport = sys.argv[1] if len(sys.argv) > 1 else "stdio"
    mcp.run(transport=transport)

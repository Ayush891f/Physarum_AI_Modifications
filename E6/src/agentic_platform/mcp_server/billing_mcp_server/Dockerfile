FROM python:3.12-slim

WORKDIR /app

COPY src/ /app/src/
COPY pyproject.toml /app/

RUN pip install --no-cache-dir uv && \
    uv pip install --system -e .

COPY src/agentic_platform/mcp_server/billing_mcp_server/requirements.txt /app/
RUN uv pip install --system -r requirements.txt

EXPOSE 8080
CMD ["python", "-m", "agentic_platform.mcp_server.billing_mcp_server.server", "streamable-http"]

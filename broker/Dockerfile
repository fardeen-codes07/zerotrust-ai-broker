FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim
WORKDIR /app
COPY sentinel-sandbox /app/sentinel-sandbox
COPY broker /app/broker
WORKDIR /app/broker
ENV PYTHONPATH=/app/broker SENTINEL_BROKER_HOST=0.0.0.0 SENTINEL_BROKER_PORT=8200 \
    BROKER_POLICY_FILE=/app/broker/policies/policy.yaml BROKER_AUDIT_PATH=/var/log/zerotrust/audit.jsonl
RUN uv sync --project /app/broker --no-dev
RUN useradd --uid 10001 --create-home brokeruser && mkdir -p /var/log/zerotrust /app/broker/runs && chown -R brokeruser:brokeruser /var/log/zerotrust /app/broker/runs
USER brokeruser
EXPOSE 8200
HEALTHCHECK --interval=30s --timeout=3s --start-period=60s --retries=3 CMD ["python", "healthcheck.py"]
CMD ["uv", "run", "--no-sync", "--project", "/app/broker", "python", "serve.py"]

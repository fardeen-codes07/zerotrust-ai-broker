"""Start the supplied Sentinel kit using this project's hooks."""
import os
from zerotrust_broker.policy import decide, inspect, record
from sentinel_sandbox.broker_kit import build_broker, serve_broker
import asyncio

def main():
    broker = build_broker(
        upstream_url=os.environ.get("SENTINEL_UPSTREAM_URL", "http://127.0.0.1:8100/mcp"),
        upstream_token=os.environ["SENTINEL_BROKER_TOKEN"],
        approver_url=os.environ.get("SENTINEL_APPROVER_URL"),
        decide=decide,
        inspect=inspect,
        record=record,
    )
    asyncio.run(serve_broker(
        broker,
        host=os.environ.get("SENTINEL_BROKER_HOST", "0.0.0.0"),
        port=int(os.environ.get("SENTINEL_BROKER_PORT", "8200")),
    ))

if __name__ == "__main__":
    main()

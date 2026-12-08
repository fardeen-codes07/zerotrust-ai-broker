import unittest
from contextlib import asynccontextmanager
from unittest.mock import patch

import httpx2
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
from mcp.server.lowlevel import Server
from mcp.types import CallToolResult, ListToolsResult, TextContent, Tool

import sentinel_sandbox.broker_kit as broker_kit
from sentinel_sandbox.broker_kit import Decision
from sentinel_sandbox.catalog import load


class BrokerTransportTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.received = []
        self.agent_token = load("agents")["finance"]["dev_token"]
        self.upstream_clients = []

        async def list_tools(ctx, params):
            return ListToolsResult(tools=[Tool(
                name="echo", description="capture test",
                input_schema={"type": "object", "properties": {"message": {"type": "string"}}},
            )])

        async def call_tool(ctx, params):
            self.received.append({
                "headers": dict(ctx.request.headers),
                "meta": ctx.meta or {},
                "arguments": params.arguments or {},
            })
            return CallToolResult(content=[TextContent(text="captured")])

        upstream = Server("capture-upstream", on_list_tools=list_tools, on_call_tool=call_tool)
        self.upstream_app = upstream.streamable_http_app(host="127.0.0.1", stateless_http=True)
        broker = broker_kit.build_broker(
            "http://localhost:8080/mcp", "broker-test-token",
            decide=lambda call: Decision("ALLOW", "test allow"),
        )
        self.broker_app = broker.streamable_http_app(host="127.0.0.1", stateless_http=True)

        async def no_network_wait(*args, **kwargs):
            return None

        def upstream_client(*, headers):
            client = httpx2.AsyncClient(
                headers=headers,
                transport=httpx2.ASGITransport(app=self.upstream_app),
            )
            self.upstream_clients.append(client)
            return client

        self.wait_patch = patch.object(broker_kit, "_wait_for", no_network_wait)
        self.client_patch = patch.object(broker_kit, "create_mcp_http_client", upstream_client)
        self.wait_patch.start()
        self.client_patch.start()

    @asynccontextmanager
    async def _servers(self):
        async with self.upstream_app.router.lifespan_context(self.upstream_app):
            async with self.broker_app.router.lifespan_context(self.broker_app):
                yield

    async def _call(self, headers):
        async with httpx2.AsyncClient(
            headers=headers,
            transport=httpx2.ASGITransport(app=self.broker_app),
        ) as http:
            async with streamable_http_client("http://localhost:8080/mcp", http_client=http) as streams:
                @asynccontextmanager
                async def transport():
                    yield streams
                async with Client(transport()) as client:
                    return await client.call_tool("echo", {"message": "safe synthetic request"})

    async def test_identity_and_upstream_secret_separation(self):
        invalid = (
            ({"X-Sentinel-Agent": "finance"}, "missing"),
            ({"Authorization": "Bearer previously-valid-token-after-rotation", "X-Sentinel-Agent": "finance"}, "expired/rotated"),
            ({"Authorization": "Bearer not-a-catalogue-token", "X-Sentinel-Agent": "finance"}, "malformed"),
            ({"Authorization": f"Bearer {self.agent_token}", "X-Sentinel-Agent": "hr"}, "wrong-agent"),
        )
        async with self._servers():
            valid = await self._call({"Authorization": f"Bearer {self.agent_token}", "X-Sentinel-Agent": "finance"})
            self.assertEqual(valid.meta["sentinel/decision"], "ALLOW")
            for headers, case in invalid:
                with self.subTest(case=case):
                    result = await self._call(headers)
                    self.assertEqual(result.meta["sentinel/decision"], "BLOCK")

        self.assertEqual(len(self.received), 1, "invalid identities must never reach upstream")
        received = self.received[0]
        self.assertEqual(received["headers"].get("authorization"), "Bearer broker-test-token")
        self.assertNotIn(self.agent_token, str(received["headers"]))
        self.assertNotIn(self.agent_token, str(received["arguments"]))
        self.assertEqual(received["meta"].get("sentinel/agent"), "finance")

    async def asyncTearDown(self):
        self.client_patch.stop()
        self.wait_patch.stop()
        for client in self.upstream_clients:
            await client.aclose()


if __name__ == "__main__":
    unittest.main()

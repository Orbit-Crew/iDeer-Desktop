"""Linux controlled peer, real MCP fixture, and durable replay acceptance."""
import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from websockets.asyncio.server import serve

from core.mcp import LocalMCPService, MCPSpec, MCPSupervisor
from core.policy import LocalPolicy
from core.task_guard import TaskGuard
from core.transport import LocalRuntimeClient

ROOT = Path(__file__).resolve().parents[5]
# Only the unchanged, pinned Server protocol fixture, never Server application code.
sys.path.insert(0, str(ROOT / "local-runtime/tests"))
from server_protocol import MessageType, TaskEnvelope, public_key_text, sign_envelope


def test_linux_signed_mcp_rejections_and_durable_replay(tmp_path):
    async def scenario():
        device = Ed25519PrivateKey.generate()
        broker_key = Ed25519PrivateKey.generate()
        ledger = tmp_path / "count.txt"
        ledger.write_text("")
        capability = "local.mcp.fixture.echo"
        records = []

        def frame(task_id, payload, **options):
            return sign_envelope(private_key=broker_key, message_type=MessageType.TASK,
                                 device_id="test-97-linux", session_id="session-97-linux", task_id=task_id,
                                 payload={"run_id": "run-97-linux", **payload}, **options)

        @asynccontextmanager
        async def connected(deny=False):
            ready = asyncio.Queue()

            async def peer(socket):
                await ready.put(socket)
                await socket.wait_closed()

            policy = LocalPolicy(denied_capabilities=frozenset({capability})) if deny else LocalPolicy(
                always_allow_capabilities=frozenset({capability}))
            supervisor = MCPSupervisor([MCPSpec(
                name="fixture", transport="stdio",
                command=(sys.executable, str(ROOT / "local-runtime/tests/fixtures/counting_mcp_server.py")),
                env={"MCP_COUNT": str(ledger), "MCP_PID": str(tmp_path / "mcp.pid")})])
            async with serve(peer, "127.0.0.1", 0) as server:
                client = LocalRuntimeClient(
                    server_url=f"ws://127.0.0.1:{server.sockets[0].getsockname()[1]}",
                    device_id="test-97-linux", session_id="session-97-linux", session_token="isolated-test-token",
                    private_key=device, server_public_key=public_key_text(broker_key.public_key()),
                    policy=policy, mcp_service=LocalMCPService(supervisor, policy=policy),
                    task_guard=TaskGuard(tmp_path / "tasks.db"))
                running = None
                try:
                    await supervisor.start_all()
                    running = asyncio.create_task(client.run())
                    socket = await asyncio.wait_for(ready.get(), 5)
                    hello = TaskEnvelope.model_validate_json(await asyncio.wait_for(socket.recv(), 5))
                    hello.verify(public_key=device.public_key(), expected_device_id="test-97-linux",
                                 expected_session_id="session-97-linux")
                    await socket.send(sign_envelope(
                        private_key=broker_key, message_type=MessageType.HELLO,
                        device_id="test-97-linux", session_id="session-97-linux",
                        payload={"server_public_key": public_key_text(broker_key.public_key()),
                                 "protocol_version": "1"}).model_dump_json(by_alias=True))
                    yield socket
                finally:
                    await client.shutdown()
                    if running is not None:
                        running.cancel()
                        await asyncio.gather(running, return_exceptions=True)
                    await supervisor.stop_all()

        async def receive(socket, envelope):
            await socket.send(envelope.model_dump_json(by_alias=True))
            async with asyncio.timeout(10):
                while True:
                    result = TaskEnvelope.model_validate_json(await socket.recv())
                    result.verify(public_key=device.public_key(), expected_device_id="test-97-linux",
                                  expected_session_id="session-97-linux")
                    if result.type in {MessageType.TASK_RESULT, MessageType.ERROR}:
                        assert result.task_id == envelope.task_id
                        records.append({"task_id": result.task_id, "signature": "verified",
                                        "payload_hash": result.payload_hash, "payload": result.payload,
                                        "ledger": ledger.read_text()})
                        return result

        payload = {"operation": capability, "arguments": {"value": "T97-linux-mcp-marker"}}
        valid = frame("mcp-97-linux", payload)
        async with connected() as socket:
            echo = await receive(socket, frame("echo-97-linux", {"operation": "echo", "value": "T97-linux-echo-marker"}))
            assert echo.payload["result"] == "T97-linux-echo-marker"
            assert echo.payload["receipt"]["task_id"] == "echo-97-linux"
            result = await receive(socket, valid)
            assert result.payload["result"]["content"] == [{"type": "text", "text": "T97-linux-mcp-marker"}]
            assert result.payload["receipt"]["task_id"] == "mcp-97-linux"
            assert result.payload["receipt"]["run_id"] == "run-97-linux"
            assert ledger.read_text() == "T97-linux-mcp-marker\n"
            invalid = frame("bad-97-linux", payload).model_copy(update={"signature": "A" * 86 + "=="})
            expired = frame("expired-97-linux", payload, expires_at=datetime.now(timezone.utc) - timedelta(seconds=1))
            for envelope, code in [(invalid, "SIGNATURE_INVALID"), (expired, "MESSAGE_EXPIRED"), (valid, "TASK_REPLAYED")]:
                rejected = await receive(socket, envelope)
                assert rejected.type == MessageType.ERROR
                assert rejected.payload["error_code"] == code
                assert rejected.payload["receipt"]["status"] == "denied"
                assert ledger.read_text() == "T97-linux-mcp-marker\n"

        # A fresh Runtime client/supervisor uses the same on-disk admission DB.
        async with connected(deny=True) as socket:
            denied = await receive(socket, frame("deny-97-linux", payload))
            assert denied.payload["error_code"] == "LOCAL_POLICY_DENIED"
            assert denied.payload["receipt"]["status"] == "denied"
            replay = await receive(socket, valid)
            assert replay.payload["error_code"] == "TASK_REPLAYED"
            assert ledger.read_text() == "T97-linux-mcp-marker\n"

        evidence = os.environ.get("IDEER_TEST_EVIDENCE")
        if evidence:
            Path(evidence, "signed-mcp.json").write_text(json.dumps({
                "outcomes": records, "ledger": ledger.read_text(), "mcp_execution_count": 1,
                "restart": "new client and supervisor, same SQLite database",
                "scope": "controlled protocol peer, in-process Runtime, real MCP subprocess; no OS credential backend"}, indent=2))

    asyncio.run(scenario())

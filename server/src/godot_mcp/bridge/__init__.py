"""GodotBridge — TCP client for Godot Editor communication.

Simplified bridge without engine-reload tracking or compile-state probing.
Godot's plugin lifecycle (_EnterTree/_ExitTree) handles restarts cleanly.
"""
import asyncio
import contextlib
import json
import os
import socket
import time
import uuid
from dataclasses import dataclass

from biome_mcp.errors import BiomeError, ErrorCode
from biome_mcp.transport.framing import (
    apply_socket_options,
    frame_read_with_timeout,
    frame_write,
)

from ..constants import (
    CONNECT_TIMEOUT,
    DEFAULT_PORT,
    MAX_RETRIES,
    SESSION_TIMEOUT,
    STARTUP_GRACE_S,
)
from ..constants import (
    DEFAULT_HOST as DEFAULT_HOST,
)
from ._constants import _BACKOFF_MAX_S, _BACKOFF_MIN_S, _HARD_DEADLINE_S, _MAX_FRAME_BYTES
from .command_ledger import CommandLedger, CommandStatus
from .editor_identity import EditorIdentity, _CandidateIdentityError
from .heartbeat import HeartbeatMixin
from .lockfile import read_pid_from_port_file
from .send_pipeline import SendPipelineMixin
from .state import BridgeState

logger = __import__("logging").getLogger(__name__)

PROTOCOL_VERSION = 3


def _canonical_project_path(path: str | os.PathLike[str]) -> str:
    return os.path.normcase(os.path.realpath(os.path.abspath(os.fspath(path))))


@dataclass
class VersionInfo:
    proto: int = 0
    plugin: str = ""
    stamp: str = ""


class GodotBridge(HeartbeatMixin, SendPipelineMixin):
    """TCP client for Godot Editor communication."""

    # HeartbeatMixin timing overrides — match godot-specific constants
    _HEARTBEAT_STARTUP_GRACE_S: float = STARTUP_GRACE_S
    _HEARTBEAT_HARD_DEADLINE_S: float = _HARD_DEADLINE_S
    _HB_BACKOFF_MIN_S: float = _BACKOFF_MIN_S
    _HB_BACKOFF_MAX_S: float = _BACKOFF_MAX_S

    def _is_dormant(self) -> bool:
        return self._state == BridgeState.DORMANT

    def _mark_failed(self) -> None:
        self._state = BridgeState.FAILED

    def __init__(
        self,
        host: str | None = None,
        port: int | None = None,
        port_discoverer=None,
        expected_project_path: str | os.PathLike[str] | None = None,
        is_retry_safe=None,
    ):
        self._host = host or os.environ.get("GODOT_MCP_HOST", "127.0.0.1")
        try:
            self._port = port or int(os.environ.get("GODOT_MCP_PORT", str(DEFAULT_PORT)))
        except ValueError:
            self._port = DEFAULT_PORT

        self._reader = None
        self._writer = None
        self._counter = 0
        self._lock = asyncio.Lock()
        self._state: BridgeState = BridgeState.DISCONNECTED

        self._expected_project_path: str | None = (
            _canonical_project_path(expected_project_path)
            if expected_project_path else None
        )

        self._first_failure_ts: float | None = None
        self._reconnect_started_at: float | None = None
        self._hard_deadline_started_at: float | None = None
        self._last_port_sweep_at: float = 0.0
        self._last_contact_at: float | None = None

        self._on_reconnect_callbacks: list = []
        self._heartbeat_task: asyncio.Task | None = None
        self._heartbeat_interval: float = 15.0
        self._ping_failures: int = 0
        self._ping_stall_failures: int = 0
        self._last_reconnect_at: float = 0.0
        self._reconnect_backoff: float = _BACKOFF_MIN_S
        self._ppid_mismatch_count: int = 0
        self._orphan_detected_at: float | None = None
        self._pinned_port: int | None = None
        self._pinned_pid: int | None = None
        self._port_drift: tuple[int, int] | None = None

        self._bridge_id: str = f"br-{os.getpid():x}-{id(self) & 0xFFFF:04x}"
        self._is_retry_safe = is_retry_safe or (lambda cmd: False)
        self._port_discoverer = port_discoverer

        self._send_queue: asyncio.Queue = asyncio.Queue()
        self._queue_consumer_task: asyncio.Task | None = None

        # SendPipelineMixin protocol attributes
        self._max_retries = MAX_RETRIES
        self._session_timeout = SESSION_TIMEOUT
        self._backoff_min_s = _BACKOFF_MIN_S
        self._backoff_max_s = _BACKOFF_MAX_S
        self._max_frame_bytes = _MAX_FRAME_BYTES

        self._session_id: str = str(uuid.uuid4())
        self._lock_token: str = str(uuid.uuid4())
        self._started_at_utc: str = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

        self._editor_identity: EditorIdentity | None = None
        self._ledger: CommandLedger = CommandLedger()

    # --- Properties ---

    @property
    def connected(self) -> bool:
        return self._writer is not None and not self._writer.is_closing()

    @property
    def status(self) -> str:
        return self._state.value

    @property
    def session_id(self) -> str:
        return self._session_id

    @property
    def pending_queue_depth(self) -> int:
        return self._send_queue.qsize()

    # --- Connect / Reconnect ---

    async def connect(self) -> None:
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(self._host, self._port),
                timeout=CONNECT_TIMEOUT,
            )
        except (OSError, asyncio.TimeoutError) as exc:
            raise BiomeError(ErrorCode.CONNECTION_LOST, str(exc)) from exc
        apply_socket_options(writer.get_extra_info("socket"))
        try:
            await self._verify_candidate_project(reader, writer, self._port)
        except BaseException:
            await self._close_candidate(writer)
            raise
        self._reader = reader
        self._writer = writer
        self._state = BridgeState.CONNECTED
        self._pin_candidate(self._port)

    @staticmethod
    async def _close_candidate(writer) -> None:
        writer.close()
        with contextlib.suppress(Exception):
            await writer.wait_closed()

    async def _verify_candidate_project(self, reader, writer, port: int) -> None:
        if self._expected_project_path is None:
            return

        request = json.dumps(
            {"id": "project-identity", "cmd": "editor", "args": {"action": "project_path"}},
            ensure_ascii=False,
        ).encode("utf-8")
        frame_write(writer, request)
        await writer.drain()
        try:
            payload = await frame_read_with_timeout(reader, CONNECT_TIMEOUT)
            response = json.loads(payload.decode("utf-8"))
        except (OSError, EOFError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise _CandidateIdentityError(
                f"Godot on port {port} did not return a valid project identity"
            ) from exc

        if not isinstance(response, dict) or not response.get("ok"):
            raise _CandidateIdentityError(
                f"Godot on port {port} did not confirm its project identity"
            )
        reported = response.get("data")
        if not isinstance(reported, str) or not reported.strip():
            raise _CandidateIdentityError(
                f"Godot on port {port} returned an empty project identity"
            )
        actual = _canonical_project_path(reported.strip())
        if actual != self._expected_project_path:
            raise _CandidateIdentityError(
                f"Refusing Godot on port {port}: expected {self._expected_project_path!r}, "
                f"received {actual!r}"
            )

    async def _reconnect(self, fire_callbacks: bool = True) -> None:
        await self.close()
        candidate_port = self._pinned_port or self._discover_port() or self._port
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(self._host, candidate_port),
            timeout=CONNECT_TIMEOUT,
        )
        apply_socket_options(writer.get_extra_info("socket"))
        try:
            await self._verify_candidate_project(reader, writer, candidate_port)
        except BaseException:
            await self._close_candidate(writer)
            raise
        self._reader = reader
        self._writer = writer
        self._port = candidate_port
        self._state = BridgeState.CONNECTED
        self._first_failure_ts = None
        self._reconnect_started_at = None
        self._hard_deadline_started_at = None
        self._pin_candidate(candidate_port)
        self.start_heartbeat(self._heartbeat_interval)
        if fire_callbacks:
            for cb in self._on_reconnect_callbacks:
                with contextlib.suppress(Exception):
                    cb()

    def _discover_port(self) -> int | None:
        if self._port_discoverer is None:
            return None
        try:
            return self._port_discoverer()
        except Exception:
            return None

    def _pin_candidate(self, port: int) -> None:
        self._pinned_port = port
        try:
            self._pinned_pid = read_pid_from_port_file(
                port, project_path=self._expected_project_path
            )
        except Exception:
            self._pinned_pid = None

    # --- Lifecycle ---

    def add_reconnect_callback(self, fn) -> None:
        self._on_reconnect_callbacks.append(fn)

    async def close(self) -> None:
        if asyncio.current_task() is not self._heartbeat_task:
            self.stop_heartbeat()
        if asyncio.current_task() is not self._queue_consumer_task:
            task, self._queue_consumer_task = self._queue_consumer_task, None
            if task is not None and not task.done():
                task.cancel()
                with contextlib.suppress(asyncio.CancelledError):
                    await task
            while not self._send_queue.empty():
                try:
                    _, _, _, _, _, op_id, future = self._send_queue.get_nowait()
                    self._ledger.record(op_id, CommandStatus.FAILED)
                    if not future.done():
                        future.set_exception(BiomeError(ErrorCode.CONNECTION_LOST, "Bridge closed"))
                except asyncio.QueueEmpty:
                    break
        w = self._writer
        self._writer = None
        self._reader = None
        if w:
            sock = w.get_extra_info("socket")
            if sock is not None:
                with contextlib.suppress(OSError):
                    sock.shutdown(socket.SHUT_WR if os.name == "nt" else socket.SHUT_RDWR)
            w.close()
            with contextlib.suppress(Exception):
                await asyncio.wait_for(w.wait_closed(), timeout=2.0)

    async def suspend(self) -> bool:
        async with self._lock:
            if self._state != BridgeState.CONNECTED:
                return False
            if not self._send_queue.empty():
                return False
            self._state = BridgeState.DORMANT
        self.stop_heartbeat()
        w, self._writer = self._writer, None
        self._reader = None
        if w:
            sock = w.get_extra_info("socket")
            if sock is not None:
                with contextlib.suppress(OSError):
                    sock.shutdown(socket.SHUT_WR if os.name == "nt" else socket.SHUT_RDWR)
            w.close()
            with contextlib.suppress(Exception):
                await asyncio.wait_for(w.wait_closed(), timeout=2.0)
        self._last_reconnect_at = 0.0
        self._reconnect_backoff = _BACKOFF_MIN_S
        return self._state == BridgeState.DORMANT

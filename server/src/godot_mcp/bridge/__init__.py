"""GodotBridge — TCP client for Godot Editor communication.

Simplified bridge without engine-reload tracking or compile-state probing.
Godot's plugin lifecycle (_EnterTree/_ExitTree) handles restarts cleanly.
"""
import asyncio
import contextlib
import enum
import json
import logging
import os
import random
import socket
import struct
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

from biome_mcp.transport.framing import (
    apply_socket_options,
    frame_read_with_timeout,
    frame_write,
)

from ..constants import (
    CONNECT_TIMEOUT,
    DEFAULT_HOST,
    DEFAULT_PORT,
    MAX_RETRIES,
    MIN_RECONNECT_INTERVAL,
    SESSION_TIMEOUT,
    STARTUP_GRACE_S,
)
from .command_ledger import CommandLedger, CommandStatus, DeliveryState
from .editor_identity import EditorIdentity, _CandidateIdentityError
from .lockfile import is_pid_alive, read_pid_from_port_file, read_port_for_pid

logger = logging.getLogger(__name__)

PROTOCOL_VERSION = 3

# Reconnect backoff bounds (seconds)
_BACKOFF_MIN_S: float = 5.0
_BACKOFF_MAX_S: float = 60.0

# Hard deadline = 5× startup grace
_HARD_DEADLINE_S: float = STARTUP_GRACE_S * 5


class BridgeState(enum.Enum):
    DISCONNECTED = "disconnected"
    CONNECTED = "connected"
    FAILED = "failed"
    DORMANT = "dormant"
    WAKING = "waking"


_STATE_FACT = {
    BridgeState.DISCONNECTED: "disconnected",
    BridgeState.CONNECTED: "connected",
    BridgeState.FAILED: "failed",
    BridgeState.DORMANT: "dormant",
    BridgeState.WAKING: "waking",
}

_MAX_FRAME_BYTES: int = 10 * 1024 * 1024  # 10 MB


def _canonical_project_path(path: str | os.PathLike[str]) -> str:
    return os.path.normcase(os.path.realpath(os.path.abspath(os.fspath(path))))


@dataclass
class VersionInfo:
    proto: int = 0
    plugin: str = ""
    stamp: str = ""


class GodotBridge:
    """TCP client for Godot Editor communication."""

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
        return _STATE_FACT[self._state]

    @property
    def session_id(self) -> str:
        return self._session_id

    @property
    def pending_queue_depth(self) -> int:
        return self._send_queue.qsize()

    # --- Heartbeat ---

    def start_heartbeat(self, interval: float = 15.0) -> None:
        if self._heartbeat_task is not None and not self._heartbeat_task.done():
            return
        self._heartbeat_interval = interval
        self._heartbeat_task = asyncio.get_running_loop().create_task(
            self._heartbeat_loop(interval)
        )

    def stop_heartbeat(self) -> None:
        if self._heartbeat_task is not None:
            self._heartbeat_task.cancel()
            self._heartbeat_task = None

    async def _heartbeat_loop(self, interval: float) -> None:
        while True:
            try:
                await self._heartbeat_tick(interval)
            except asyncio.CancelledError:
                raise
            except Exception:
                await asyncio.sleep(5.0)

    async def _heartbeat_tick(self, interval: float) -> None:
        if not self.connected:
            await self._tick_disconnected()
            return
        await asyncio.sleep(interval)
        if self._lock.locked():
            return
        try:
            await self._raw_ping(timeout=5.0)
            self._ping_failures = 0
            self._ping_stall_failures = 0
        except TimeoutError:
            self._ping_failures += 1
            if self._ping_failures >= 3:
                async with self._lock:
                    await self.close()
                self._ping_failures = 0
        except Exception:
            async with self._lock:
                await self.close()
            self._ping_failures = 0

    async def _tick_disconnected(self) -> None:
        if self._state == BridgeState.DORMANT:
            return
        if self._reconnect_started_at is None:
            self._reconnect_started_at = time.monotonic()
        if self._hard_deadline_started_at is None:
            self._hard_deadline_started_at = time.monotonic()

        await asyncio.sleep(_BACKOFF_MIN_S)

        hard_elapsed = time.monotonic() - self._hard_deadline_started_at
        if hard_elapsed > _HARD_DEADLINE_S:
            self._state = BridgeState.FAILED
            return

        elapsed = time.monotonic() - self._reconnect_started_at
        if elapsed > STARTUP_GRACE_S:
            self._state = BridgeState.FAILED
            return

        await self._try_reconnect()

    async def _try_reconnect(self) -> None:
        if not self._reconnect_cooldown_ok():
            return
        self._last_reconnect_at = time.monotonic()
        async with self._lock:
            if self.connected:
                return
            try:
                await self._reconnect()
                self._ping_failures = 0
                self._reconnect_backoff = _BACKOFF_MIN_S
            except Exception:
                self._reconnect_backoff = min(
                    self._reconnect_backoff * 2 * (1.0 + random.uniform(-0.1, 0.1)),
                    _BACKOFF_MAX_S,
                )

    def _reconnect_cooldown_ok(self) -> bool:
        return (time.monotonic() - self._last_reconnect_at) >= self._reconnect_backoff

    async def _raw_ping(self, timeout: float = 5.0) -> None:
        async with self._lock:
            if not self.connected:
                raise ConnectionError("Not connected")
            self._counter += 1
            ping_id = f"hb{self._counter:04x}"
            payload = json.dumps(
                {"id": ping_id, "cmd": "ping", "args": {}}, ensure_ascii=False
            ).encode("utf-8")
            frame_write(self._writer, payload)
            await self._writer.drain()
            resp = await asyncio.wait_for(self._read_response(), timeout=timeout)
            if resp.get("id") != ping_id:
                raise ConnectionError(f"Heartbeat ID mismatch: {resp.get('id')} != {ping_id}")
            self._last_contact_at = time.monotonic()

    # --- Connect / Reconnect ---

    async def connect(self) -> None:
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(self._host, self._port),
            timeout=CONNECT_TIMEOUT,
        )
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

    # --- Send ---

    async def send(self, cmd: str, args: dict, timeout: float = 30.0) -> dict:
        if self._state == BridgeState.FAILED:
            if not self._reconnect_cooldown_ok():
                raise ConnectionError("Reconnect cooldown active — retry in a moment")
            self._last_reconnect_at = time.monotonic()
            try:
                async with self._lock:
                    await self._reconnect(fire_callbacks=False)
            except Exception:
                raise ConnectionError(self._describe_failure(cmd)) from None

        self._counter += 1
        msg_id = f"{self._counter:04x}"
        operation_id = str(uuid.uuid4())
        self._ledger.record(operation_id, CommandStatus.SENT)

        payload = json.dumps(
            {"id": msg_id, "cmd": cmd, "args": args, "op_id": operation_id},
            ensure_ascii=False,
        ).encode("utf-8")
        if len(payload) > _MAX_FRAME_BYTES:
            raise ConnectionError(f"Outbound payload too large: {len(payload)} bytes")

        session_deadline = time.monotonic() + SESSION_TIMEOUT
        future: asyncio.Future = asyncio.get_running_loop().create_future()

        if self._queue_consumer_task is None or self._queue_consumer_task.done():
            self._queue_consumer_task = asyncio.create_task(self._queue_consumer())

        await self._send_queue.put(
            (cmd, payload, msg_id, timeout, session_deadline, operation_id, future)
        )
        try:
            return await future
        except asyncio.CancelledError:
            await self.close()
            raise

    async def _queue_consumer(self) -> None:
        while True:
            try:
                cmd, payload, msg_id, timeout, deadline, op_id, future = (
                    await self._send_queue.get()
                )
            except asyncio.CancelledError:
                raise
            try:
                result = await self._send_with_retry(
                    cmd, payload, msg_id, timeout, deadline, op_id
                )
                self._ledger.record(op_id, CommandStatus.COMPLETED, result)
                self._last_contact_at = time.monotonic()
                if not future.done():
                    future.set_result(result)
            except asyncio.CancelledError:
                if not future.done():
                    future.cancel()
                raise
            except Exception as exc:
                if not future.done():
                    future.set_exception(exc)
            finally:
                self._send_queue.task_done()

    async def _send_with_retry(
        self, cmd: str, payload: bytes, msg_id: str,
        timeout: float, session_deadline: float, op_id: str = ""
    ) -> dict:
        attempt = 0
        delivery = DeliveryState.UNSENT

        while attempt <= MAX_RETRIES:
            if time.monotonic() > session_deadline:
                raise TimeoutError(f"Session deadline ({SESSION_TIMEOUT}s) exceeded")

            delivery = DeliveryState.UNSENT
            try:
                async with self._lock:
                    if not self.connected:
                        if self._state == BridgeState.DORMANT:
                            self._state = BridgeState.WAKING
                        self._last_reconnect_at = time.monotonic()
                        await self._reconnect(fire_callbacks=False)
                    frame_write(self._writer, payload)
                    delivery = DeliveryState.SENT
                    self._ledger.record(op_id, CommandStatus.ACCEPTED)
                    await self._writer.drain()
                    result = await asyncio.wait_for(self._read_response(), timeout=timeout)
            except (OSError, asyncio.IncompleteReadError, json.JSONDecodeError,
                    UnicodeDecodeError, RuntimeError) as e:
                async with self._lock:
                    await self.close()
                if self._first_failure_ts is None:
                    self._first_failure_ts = time.monotonic()

                # Safety: don't retry if frame was delivered and cmd is not safe to resend
                if delivery == DeliveryState.SENT and not self._is_retry_safe(cmd):
                    self._ledger.record(op_id, CommandStatus.FAILED)
                    raise ConnectionError(self._describe_failure(cmd)) from e

                if attempt >= MAX_RETRIES:
                    self._ledger.record(op_id, CommandStatus.FAILED)
                    raise ConnectionError(self._describe_failure(cmd)) from e

                attempt += 1
                delay = min(_BACKOFF_MIN_S * (2 ** attempt), _BACKOFF_MAX_S)
                await asyncio.sleep(delay + random.uniform(0, delay * 0.1))
                continue

            if result.get("id") != msg_id:
                async with self._lock:
                    await self.close()
                raise ConnectionError(
                    f"Response ID mismatch: expected {msg_id}, got {result.get('id')}"
                )

            delivery = DeliveryState.DELIVERED
            self._state = BridgeState.CONNECTED
            if self._first_failure_ts is not None:
                self._first_failure_ts = None
            return result

        raise RuntimeError(
            f"_send_with_retry exhausted {MAX_RETRIES} retries for cmd={cmd!r}"
        )

    def _describe_failure(self, cmd: str) -> str:
        return (
            f"Godot editor not responding (process dead? plugin disabled?). "
            f"Check port :{self._port} and ensure the Biome MCP plugin is enabled."
        )

    async def _read_response(self) -> dict:
        header = await self._reader.readexactly(4)
        length = struct.unpack("!I", header)[0]
        if length == 0 or length > _MAX_FRAME_BYTES:
            raise ConnectionError(
                f"Protocol desync: length prefix {length} — reconnecting"
            )
        payload = await self._reader.readexactly(length)
        data = json.loads(payload.decode("utf-8"))
        if not isinstance(data, dict):
            raise ConnectionError(
                f"Protocol desync: expected JSON object, got {type(data).__name__}"
            )
        return data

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
                        future.set_exception(ConnectionError("Bridge closed"))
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

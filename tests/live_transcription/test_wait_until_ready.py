"""``wait_until_ready`` must tell a session that became ready from one that closed first."""

from __future__ import annotations

import asyncio
import json
import typing

import pytest

from camb.live_transcription import (
    LiveTranscriptionConnectError,
    LiveTranscriptionSession,
    connect,
)


class FakeServerTransport:
    """A transport whose server side is driven by the test."""

    def __init__(self) -> None:
        self._server_frames: "asyncio.Queue[typing.Optional[str]]" = asyncio.Queue()
        self.close_code: typing.Optional[int] = None
        self.close_reason: typing.Optional[str] = None

    async def connect(self, url: str, headers: typing.Dict[str, str]) -> None:
        pass

    async def send_text(self, data: str) -> None:
        pass

    async def send_bytes(self, data: bytes) -> None:
        pass

    def __aiter__(self) -> typing.AsyncIterator[str]:
        return self._receive_server_frames()

    async def _receive_server_frames(self) -> typing.AsyncIterator[str]:
        while True:
            frame = await self._server_frames.get()
            if frame is None:
                return
            yield frame

    async def close(self, code: int = 1000) -> None:
        self.server_closes(code)

    def send_server_event(self, event: typing.Dict[str, typing.Any]) -> None:
        self._server_frames.put_nowait(json.dumps(event))

    def server_closes(self, code: int, reason: str = "") -> None:
        self.close_code = code
        self.close_reason = reason
        self._server_frames.put_nowait(None)


async def open_session(transport: FakeServerTransport) -> LiveTranscriptionSession:
    return await connect("test-api-key", transport=transport)


def test_raises_when_the_server_closes_before_ready() -> None:
    async def scenario() -> None:
        transport = FakeServerTransport()
        session = await open_session(transport)
        transport.send_server_event({"type": "Error", "message": "bad key"})
        transport.server_closes(1008, "bad key")

        with pytest.raises(LiveTranscriptionConnectError, match="1008.*bad key"):
            await session.wait_until_ready(timeout=5)
        assert not session.is_ready

    asyncio.run(scenario())


def test_returns_once_the_server_is_ready() -> None:
    async def scenario() -> None:
        transport = FakeServerTransport()
        session = await open_session(transport)
        assert not session.is_ready
        transport.send_server_event({"type": "Ready"})

        await session.wait_until_ready(timeout=5)
        assert session.is_ready
        await session.close()

    asyncio.run(scenario())


def test_does_not_raise_when_a_ready_session_closes_later() -> None:
    async def scenario() -> None:
        transport = FakeServerTransport()
        session = await open_session(transport)
        transport.send_server_event({"type": "Ready"})
        transport.server_closes(1000)
        await session.run_until_closed()

        await session.wait_until_ready(timeout=5)
        assert session.is_ready

    asyncio.run(scenario())


def test_still_times_out_while_the_connection_stays_open() -> None:
    async def scenario() -> None:
        session = await open_session(FakeServerTransport())
        with pytest.raises(asyncio.TimeoutError):
            await session.wait_until_ready(timeout=0.01)
        await session.close()

    asyncio.run(scenario())

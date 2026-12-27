"""Closing a session, or a session pair, from inside one of its own event handlers."""

from __future__ import annotations

import asyncio
import json
import typing

import pytest

import camb.live_transcription as live_transcription
import camb.realtime as realtime


class FakeServerTransport:
    """A transport whose server side is driven by the test."""

    def __init__(self) -> None:
        self._frames: "asyncio.Queue[typing.Optional[str]]" = asyncio.Queue()
        self.close_code: typing.Optional[int] = None
        self.close_reason: typing.Optional[str] = None

    async def connect(self, url: str, headers: typing.Dict[str, str]) -> None:
        pass

    async def send_text(self, data: str) -> None:
        pass

    async def send_bytes(self, data: bytes) -> None:
        pass

    async def __aiter__(self) -> typing.AsyncIterator[str]:
        while True:
            frame = await self._frames.get()
            if frame is None:
                return
            yield frame

    async def close(self, code: int = 1000) -> None:
        self.close_code = code
        self._frames.put_nowait(None)

    def send_error_event(self, wire_type: str) -> None:
        event = {"type": wire_type, "code": "quota", "message": "quota exceeded"}
        self._frames.put_nowait(json.dumps(event))


async def _connect_live_transcription(transport: FakeServerTransport) -> typing.Any:
    return await live_transcription.connect("key", transport=transport)


async def _connect_realtime(transport: FakeServerTransport) -> typing.Any:
    return await realtime.connect(
        "key", transport=transport, source_language="en", target_language="es"
    )


async def _close_from_error_handler(
    session: typing.Any,
    error_event: typing.Any,
    transport: FakeServerTransport,
    close: typing.Callable[[], typing.Awaitable[None]],
) -> typing.List[str]:
    """Close on the first error event and return what happened, in order."""
    outcome: typing.List[str] = []

    async def on_error(_event: typing.Any) -> None:
        try:
            await close()
        except BaseException as exc:
            outcome.append(type(exc).__name__)
            raise
        outcome.append("close returned")

    session.on(error_event, on_error)
    transport.send_error_event(error_event.value)
    await asyncio.wait_for(session.run_until_closed(), timeout=2)
    return outcome


@pytest.mark.parametrize(
    "connect, error_event",
    [
        (_connect_live_transcription, live_transcription.ServerMessageType.ERROR),
        (_connect_realtime, realtime.ServerEventType.ERROR),
    ],
    ids=["live_transcription", "realtime"],
)
def test_a_handler_can_close_its_session(connect: typing.Any, error_event: typing.Any) -> None:
    async def scenario() -> typing.List[str]:
        transport = FakeServerTransport()
        session = await connect(transport)
        return await _close_from_error_handler(session, error_event, transport, session.close)

    assert asyncio.run(scenario()) == ["close returned"]


@pytest.mark.parametrize("closing_side", [0, 1], ids=["local_speaker", "other_party"])
def test_a_handler_can_close_its_session_pair(closing_side: int) -> None:
    async def scenario() -> typing.List[str]:
        transports: typing.List[FakeServerTransport] = []

        def transport_factory() -> FakeServerTransport:
            transports.append(FakeServerTransport())
            return transports[-1]

        pair = await realtime.connect_session_pair(
            "key",
            transport_factory=transport_factory,
            local_speaker={"target_language": "es"},
            other_party={"target_language": "en"},
        )
        sessions = (pair.local_speaker_session, pair.other_party_session)
        outcome = await _close_from_error_handler(
            sessions[closing_side],
            realtime.ServerEventType.ERROR,
            transports[closing_side],
            pair.close,
        )
        assert [session.is_closed for session in sessions] == [True, True]
        assert [transport.close_code for transport in transports] == [1000, 1000]
        return outcome

    assert asyncio.run(scenario()) == ["close returned"]

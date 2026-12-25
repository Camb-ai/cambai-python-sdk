"""Verify RealtimeClient honors custom realtime_base_url and per-call base_url overrides."""

from __future__ import annotations

import asyncio
import json
import typing

import httpx
import pytest

from camb.core.client_wrapper import SyncClientWrapper
from camb.realtime.client import RealtimeClient


class RecordingTransport:
    def __init__(self) -> None:
        self.url: typing.Optional[str] = None
        self.headers: typing.Dict[str, str] = {}
        self.sent_events: typing.List[typing.Dict[str, typing.Any]] = []
        self._frames: "asyncio.Queue[typing.Optional[str]]" = asyncio.Queue()
        self._close_code: typing.Optional[int] = None
        self._close_reason: typing.Optional[str] = None

    async def connect(self, url: str, headers: typing.Dict[str, str]) -> None:
        self.url = url
        self.headers = dict(headers)

    async def send_text(self, data: str) -> None:
        self.sent_events.append(json.loads(data))

    async def send_bytes(self, data: bytes) -> None:
        raise AssertionError("unexpected binary send")

    def __aiter__(self) -> typing.AsyncIterator[str]:
        return self._iter_frames()

    async def _iter_frames(self) -> typing.AsyncIterator[str]:
        while True:
            frame = await self._frames.get()
            if frame is None:
                return
            yield frame

    async def close(self, code: int = 1000) -> None:
        self._close_code = code
        self._frames.put_nowait(None)

    @property
    def close_code(self) -> typing.Optional[int]:
        return self._close_code

    @property
    def close_reason(self) -> typing.Optional[str]:
        return self._close_reason


def _make_wrapper() -> SyncClientWrapper:
    return SyncClientWrapper(
        base_url="https://client.camb.ai/apis",
        api_key="test-key",
        httpx_client=httpx.Client(),
    )


@pytest.mark.asyncio
async def test_realtime_client_uses_configured_realtime_base_url() -> None:
    transport = RecordingTransport()
    rt = RealtimeClient(
        client_wrapper=_make_wrapper(),
        realtime_base_url="wss://staging.realtime.camb.ai",
    )

    session = await rt.connect(
        source_language="en-US",
        target_language="ar-SA",
        transport=transport,
    )
    try:
        assert transport.url is not None
        assert transport.url.startswith("wss://staging.realtime.camb.ai/")
    finally:
        await session.close()


@pytest.mark.asyncio
async def test_realtime_client_connect_accepts_per_call_base_url_override() -> None:
    transport = RecordingTransport()
    rt = RealtimeClient(
        client_wrapper=_make_wrapper(),
        realtime_base_url="wss://staging.realtime.camb.ai",
    )

    session = await rt.connect(
        source_language="en-US",
        target_language="ar-SA",
        base_url="https://regional.camb.ai",
        transport=transport,
    )
    try:
        assert transport.url is not None
        assert transport.url.startswith("wss://regional.camb.ai/")
    finally:
        await session.close()


@pytest.mark.asyncio
async def test_realtime_client_session_pair_honors_base_url() -> None:
    transports: typing.List[RecordingTransport] = []

    def factory() -> RecordingTransport:
        t = RecordingTransport()
        transports.append(t)
        return t

    rt = RealtimeClient(
        client_wrapper=_make_wrapper(),
        realtime_base_url="wss://staging.realtime.camb.ai",
    )

    pair = await rt.connect_session_pair(
        mode="slow",
        base_url="wss://eu.realtime.camb.ai",
        transport_factory=factory,
    )
    try:
        assert len(transports) == 2
        for t in transports:
            assert t.url is not None
            assert t.url.startswith("wss://eu.realtime.camb.ai/")
    finally:
        await pair.close()

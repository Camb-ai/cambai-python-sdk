import asyncio
import json
import typing
import unittest

import httpx

from camb import CreateStreamTtsRequestPayloadSpeechModel
from camb.client import AsyncCambAI, CambAI
from camb.text_to_speech import (
    CreateStreamTtsRequestPayloadSpeechModel as TtsSpeechModel,
)


EXPECTED_SPEECH_MODELS = (
    "mars-x-instruct",
    "mars-8.1-flash",
    "mars-8.1-pro",
    "mars-x.b-instruct",
    "mars-81-flash",
    "mars-81",
    "mars-omni",
    "mars-pro",
    "mars-instruct",
    "mars-flash",
)

REMOVED_MODELS = (
    "mars-8.1-flash-reader",
    "mars-8.1-flash-beta",
    "mars-8.1-pro-beta",
)

INVALID_LEGACY_MODELS = (
    "auto",
    "mars-8",
    "mars-8-flash",
    "mars-8-instruct",
    "mars-7",
    "mars-6",
)

DUB_BASE = {
    "video_url": "https://example.com/video.mp4",
    "source_language": 1,
    "target_languages": [54],
}


def _extract_literal_values(type_alias: typing.Any) -> typing.Tuple[str, ...]:
    for arg in typing.get_args(type_alias):
        if typing.get_origin(arg) is typing.Literal:
            return tuple(typing.get_args(arg))
    raise AssertionError(f"No Literal found in {type_alias!r}")


class SpeechModelTypeTests(unittest.TestCase):
    def test_canonical_speech_models_order_and_exports(self):
        self.assertIs(CreateStreamTtsRequestPayloadSpeechModel, TtsSpeechModel)
        literals = _extract_literal_values(CreateStreamTtsRequestPayloadSpeechModel)
        self.assertEqual(literals, EXPECTED_SPEECH_MODELS)
        self.assertEqual(literals[0], "mars-x-instruct")
        self.assertEqual(literals[:3], ("mars-x-instruct", "mars-8.1-flash", "mars-8.1-pro"))
        self.assertEqual(literals[-3:], ("mars-pro", "mars-instruct", "mars-flash"))
        for removed in REMOVED_MODELS:
            self.assertNotIn(removed, literals)
        for literal in literals:
            self.assertNotIn("-beta", literal)
            self.assertNotIn("reader", literal)
        for invalid in INVALID_LEGACY_MODELS:
            self.assertNotIn(invalid, literals)


class TtsSpeechModelWireTests(unittest.TestCase):
    def _invoke_tts(self, asynchronous: bool, raw: bool, **kwargs: typing.Any):
        requests: typing.List[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            requests.append(request)
            return httpx.Response(200, content=b"audio-bytes")

        transport = httpx.MockTransport(handler)
        if asynchronous:
            async def run() -> bytes:
                async with httpx.AsyncClient(transport=transport) as http:
                    sdk = AsyncCambAI(api_key="test-key", httpx_client=http)
                    if raw:
                        async with sdk.text_to_speech.with_raw_response.tts(**kwargs) as resp:
                            chunks = [chunk async for chunk in resp.data]
                            return b"".join(chunks)
                    chunks = [chunk async for chunk in sdk.text_to_speech.tts(**kwargs)]
                    return b"".join(chunks)

            audio = asyncio.run(run())
        else:
            with httpx.Client(transport=transport) as http:
                sdk = CambAI(api_key="test-key", httpx_client=http)
                if raw:
                    with sdk.text_to_speech.with_raw_response.tts(**kwargs) as resp:
                        audio = b"".join(resp.data)
                else:
                    audio = b"".join(sdk.text_to_speech.tts(**kwargs))

        self.assertEqual(audio, b"audio-bytes")
        self.assertEqual(len(requests), 1)
        return requests[0]

    def test_tts_serializes_all_canonical_models(self):
        for model in EXPECTED_SPEECH_MODELS:
            for asynchronous in (False, True):
                with self.subTest(model=model, asynchronous=asynchronous):
                    request = self._invoke_tts(
                        asynchronous=asynchronous,
                        raw=False,
                        text="Hello world",
                        language="en-us",
                        voice_id=20303,
                        speech_model=model,
                    )
                    self.assertEqual(request.method, "POST")
                    self.assertTrue(request.url.path.endswith("/tts-stream"))
                    body = json.loads(request.content)
                    self.assertEqual(body["speech_model"], model)

    def test_tts_omits_speech_model_when_not_provided(self):
        for asynchronous in (False, True):
            for raw in (False, True):
                with self.subTest(asynchronous=asynchronous, raw=raw):
                    request = self._invoke_tts(
                        asynchronous=asynchronous,
                        raw=raw,
                        text="Hello world",
                        language="en-us",
                        voice_id=20303,
                    )
                    body = json.loads(request.content)
                    self.assertNotIn("speech_model", body)

    def test_tts_user_instructions_with_instruct_models(self):
        for model in ("mars-x-instruct", "mars-instruct"):
            request = self._invoke_tts(
                asynchronous=False,
                raw=False,
                text="Great to meet you!",
                language="en-us",
                voice_id=147320,
                speech_model=model,
                user_instructions="Speak warmly.",
            )
            body = json.loads(request.content)
            self.assertEqual(body["speech_model"], model)
            self.assertEqual(body["user_instructions"], "Speak warmly.")


class DubSpeechModelWireTests(unittest.TestCase):
    def _invoke_dub(self, asynchronous: bool, raw: bool, **options: typing.Any):
        requests: typing.List[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            requests.append(request)
            return httpx.Response(200, json={"task_id": "task-123"})

        transport = httpx.MockTransport(handler)
        if asynchronous:
            async def run():
                async with httpx.AsyncClient(transport=transport) as http:
                    sdk = AsyncCambAI(api_key="test-key", httpx_client=http)
                    fn = sdk.dub.with_raw_response.end_to_end_dubbing if raw else sdk.dub.create_dub
                    return await fn(**DUB_BASE, **options)

            result = asyncio.run(run())
        else:
            with httpx.Client(transport=transport) as http:
                sdk = CambAI(api_key="test-key", httpx_client=http)
                fn = sdk.dub.with_raw_response.end_to_end_dubbing if raw else sdk.dub.create_dub
                result = fn(**DUB_BASE, **options)

        self.assertEqual(len(requests), 1)
        data = result.data if raw else result
        self.assertEqual(data.task_id, "task-123")
        return requests[0]

    def test_dub_speech_model_sent_and_omitted_in_all_clients(self):
        cases = (
            {},
            {"speech_model": "mars-8.1-pro"},
            {"speech_model": "mars-8.1-flash"},
            {"mode": "agentic", "prompt": "Keep it formal.", "speech_model": "mars-x-instruct"},
        )
        for asynchronous in (False, True):
            for raw in (False, True):
                for options in cases:
                    with self.subTest(asynchronous=asynchronous, raw=raw, options=options):
                        request = self._invoke_dub(asynchronous, raw, **options)
                        self.assertEqual(request.method, "POST")
                        self.assertTrue(request.url.path.endswith("/dub"))
                        body = json.loads(request.content)
                        self.assertEqual(body, {**DUB_BASE, "transcription_mode": "fast", **options})
                        if "speech_model" not in options:
                            self.assertNotIn("speech_model", body)


class BasetenSpeechModelValidationTests(unittest.TestCase):
    BASETEN_URL = "https://model-test.api.baseten.co/environments/production/predict"
    REQUEST_OPTIONS = {
        "additional_body_parameters": {
            "reference_audio": "https://example.com/ref.wav",
            "reference_language": "en-us",
        }
    }

    def _invoke_baseten(self, asynchronous: bool, **kwargs: typing.Any):
        requests: typing.List[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            requests.append(request)
            return httpx.Response(200, content=b"baseten-audio")

        transport = httpx.MockTransport(handler)
        provider_params = {"api_key": "baseten-key", "mars_url": self.BASETEN_URL}
        call_kwargs = {
            "text": "Hello Baseten",
            "language": "en-us",
            "request_options": self.REQUEST_OPTIONS,
            **kwargs,
        }
        if asynchronous:
            async def run() -> bytes:
                async with httpx.AsyncClient(transport=transport) as http:
                    sdk = AsyncCambAI(
                        tts_provider="baseten",
                        provider_params=provider_params,
                        httpx_client=http,
                    )
                    chunks = [chunk async for chunk in sdk.text_to_speech.tts(**call_kwargs)]
                    return b"".join(chunks)

            audio = asyncio.run(run())
        else:
            with httpx.Client(transport=transport) as http:
                sdk = CambAI(
                    tts_provider="baseten",
                    provider_params=provider_params,
                    httpx_client=http,
                )
                audio = b"".join(sdk.text_to_speech.tts(**call_kwargs))

        return audio, requests

    def test_baseten_accepts_supported_models_and_omitted(self):
        cases = (
            {},
            {"speech_model": None},
            {"speech_model": "mars-8.1-flash"},
            {"speech_model": "mars-pro"},
            {"speech_model": "mars-flash"},
        )
        for asynchronous in (False, True):
            for extra in cases:
                with self.subTest(asynchronous=asynchronous, extra=extra):
                    audio, requests = self._invoke_baseten(asynchronous, **extra)
                    self.assertEqual(audio, b"baseten-audio")
                    self.assertEqual(len(requests), 1)
                    self.assertEqual(str(requests[0].url), self.BASETEN_URL)
                    self.assertEqual(requests[0].headers["authorization"], "Api-Key baseten-key")

    def test_baseten_rejects_unsupported_models_with_accurate_message(self):
        for asynchronous in (False, True):
            for unsupported in (
                "mars-8.1-flash-beta",
                "mars-8.1-flash-reader",
                "mars-instruct",
                "mars-omni",
            ):
                with self.subTest(asynchronous=asynchronous, unsupported=unsupported):
                    with self.assertRaises(ValueError) as ctx:
                        self._invoke_baseten(asynchronous, speech_model=unsupported)
                    msg = str(ctx.exception)
                    self.assertIn("mars-8.1-flash", msg)
                    self.assertNotIn("-beta", msg)
                    self.assertIn("mars-pro", msg)
                    self.assertIn("mars-flash", msg)


if __name__ == "__main__":
    unittest.main()

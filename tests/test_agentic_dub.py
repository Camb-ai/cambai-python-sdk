import asyncio
import json
import unittest

import httpx

from camb.client import AsyncCambAI, CambAI


BASE = {"video_url": "https://example.com/video.mp4", "source_language": 1, "target_languages": [54]}
TASK_ID = "agent_00000000-0000-0000-0000-000000000001"
MESSAGE = {"side": "agent", "detail": "stopped without output", "agent": {"runs": []}}


class AgenticDubTests(unittest.TestCase):
    def invoke(self, asynchronous, raw, options=None, status="SUCCESS", message=None):
        requests = []

        def handler(request):
            requests.append(request)
            if request.method == "POST":
                return httpx.Response(200, json={"task_id": TASK_ID})
            return httpx.Response(200, json={"status": status, "run_id": 123, "message": message})

        def create(sdk):
            return sdk.dub.with_raw_response.end_to_end_dubbing if raw else sdk.dub.create_dub

        def poll(sdk):
            return sdk.dub.with_raw_response.get_end_to_end_dubbing_status if raw else sdk.dub.get_dubbing_status

        transport = httpx.MockTransport(handler)
        if asynchronous:
            async def run():
                async with httpx.AsyncClient(transport=transport) as http:
                    sdk = AsyncCambAI(api_key="test-key", httpx_client=http)
                    return await (poll(sdk)(TASK_ID) if options is None else create(sdk)(**BASE, **options))
            result = asyncio.run(run())
        else:
            with httpx.Client(transport=transport) as http:
                sdk = CambAI(api_key="test-key", httpx_client=http)
                result = poll(sdk)(TASK_ID) if options is None else create(sdk)(**BASE, **options)
        self.assertEqual(len(requests), 1)
        return (result.data if raw else result), requests[0]

    def test_create_fields_and_omission_in_all_clients(self):
        for asynchronous in (False, True):
            for raw in (False, True):
                for options in ({}, {"mode": "standard"}, {"mode": "agentic", "prompt": "Keep the tone formal."}, {"prompt": ""}):
                    with self.subTest(asynchronous=asynchronous, raw=raw, options=options):
                        result, request = self.invoke(asynchronous, raw, options)
                        self.assertEqual(result.task_id, TASK_ID)
                        self.assertEqual(request.method, "POST")
                        self.assertTrue(request.url.path.endswith("/dub"))
                        self.assertEqual(json.loads(request.content), {**BASE, "transcription_mode": "fast", **options})

    def test_agent_task_id_and_object_or_string_message_in_all_clients(self):
        for asynchronous in (False, True):
            for raw in (False, True):
                for status in ("PENDING", "SUCCESS", "ERROR"):
                    for message in (MESSAGE, "legacy message"):
                        with self.subTest(asynchronous=asynchronous, raw=raw, status=status, message=message):
                            result, request = self.invoke(asynchronous, raw, status=status, message=message)
                            self.assertEqual(request.method, "GET")
                            self.assertTrue(request.url.path.endswith("/dub/" + TASK_ID))
                            self.assertEqual(result.status, status)
                            self.assertEqual(result.message, message)
                            self.assertEqual(result.run_id, 123)


if __name__ == "__main__":
    unittest.main()

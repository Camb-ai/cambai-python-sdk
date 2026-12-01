import asyncio
import json
import unittest

import httpx

from camb import PersonalizeVideoResult
from camb.client import AsyncCambAI, CambAI
from camb.errors import UnprocessableEntityError

VIDEO = "https://example.com/explainer.mp4"
PROMPT = "Explain this to ten-year-olds"
RESULT = {
    "status": "completed",
    "video_url": "https://signed/video.mp4",
    "audio_url": "https://signed/audio.wav",
    "original_video_url": "https://signed/original.mp4",
}


class PersonalizeVideoTests(unittest.TestCase):
    def invoke(self, call, *, asynchronous, status=200, response=None):
        requests = []

        def handler(request):
            requests.append(request)
            return httpx.Response(status, json=response if response is not None else {"task_id": "task-1"})

        transport = httpx.MockTransport(handler)
        if asynchronous:

            async def run():
                async with httpx.AsyncClient(transport=transport) as http:
                    return await call(AsyncCambAI(api_key="test-key", httpx_client=http))

            result = asyncio.run(run())
        else:
            with httpx.Client(transport=transport) as http:
                result = call(CambAI(api_key="test-key", httpx_client=http))
        return result, requests

    def test_create_sends_only_the_given_fields(self):
        for asynchronous in (False, True):
            result, requests = self.invoke(
                lambda sdk: sdk.personalize_video.create_personalize_video(video_url=VIDEO, prompt=PROMPT),
                asynchronous=asynchronous,
            )
            self.assertEqual(result.task_id, "task-1")
            self.assertEqual(requests[0].method, "POST")
            self.assertTrue(requests[0].url.path.endswith("/personalize-video"))
            self.assertEqual(json.loads(requests[0].content), {"video_url": VIDEO, "prompt": PROMPT})
            self.assertEqual(requests[0].headers["x-api-key"], "test-key")

    def test_create_sends_a_file_id_upload(self):
        _, requests = self.invoke(
            lambda sdk: sdk.personalize_video.create_personalize_video(file_id="f-1", prompt=PROMPT),
            asynchronous=False,
        )
        self.assertEqual(json.loads(requests[0].content), {"file_id": "f-1", "prompt": PROMPT})

    def test_create_forwards_the_optional_fields(self):
        _, requests = self.invoke(
            lambda sdk: sdk.personalize_video.create_personalize_video(
                video_url=VIDEO, prompt=PROMPT, keep_music=False, project_name="Kids cut", folder_id=7
            ),
            asynchronous=False,
        )
        self.assertEqual(
            json.loads(requests[0].content),
            {"video_url": VIDEO, "prompt": PROMPT, "keep_music": False, "project_name": "Kids cut", "folder_id": 7},
        )

    def test_status_and_result_hit_their_paths(self):
        for asynchronous in (False, True):
            status, requests = self.invoke(
                lambda sdk: sdk.personalize_video.get_personalize_video_status("task-1"),
                asynchronous=asynchronous,
                response={"status": "SUCCESS", "run_id": 42},
            )
            self.assertEqual((requests[0].method, requests[0].url.path), ("GET", "/apis/personalize-video/task-1"))
            self.assertEqual((status.status, status.run_id), ("SUCCESS", 42))

            result, requests = self.invoke(
                lambda sdk: sdk.personalize_video.get_personalize_video_result(42),
                asynchronous=asynchronous,
                response=RESULT,
            )
            self.assertEqual(requests[0].url.path, "/apis/personalize-video-result/42")
            self.assertIsInstance(result, PersonalizeVideoResult)
            self.assertEqual(result.video_url, RESULT["video_url"])
            self.assertEqual(result.status, "completed")

    def test_validation_errors_raise(self):
        with self.assertRaises(UnprocessableEntityError):
            self.invoke(
                lambda sdk: sdk.personalize_video.create_personalize_video(video_url=VIDEO, prompt=""),
                asynchronous=False,
                status=422,
                response={"detail": [{"loc": ["body", "prompt"], "msg": "too short", "type": "value_error"}]},
            )

    def test_list_sends_only_the_given_query_parameters(self):
        for asynchronous in (False, True):
            runs, requests = self.invoke(
                lambda sdk: sdk.personalize_video.list_personalize_video_runs(limit=5),
                asynchronous=asynchronous,
                response={"runs": [{"run_id": 1, "title": "Kids cut", "status": "completed", "progress_pct": 100, "stage": "completed"}]},
            )
            self.assertEqual((requests[0].method, requests[0].url.path), ("GET", "/apis/personalize-video-runs"))
            self.assertEqual(dict(requests[0].url.params), {"limit": "5"})
            self.assertEqual((runs.runs[0].run_id, runs.runs[0].status, runs.runs[0].keep_music), (1, "completed", True))

    def test_share_posts_to_the_run(self):
        for asynchronous in (False, True):
            share, requests = self.invoke(
                lambda sdk: sdk.personalize_video.create_personalize_video_share(42),
                asynchronous=asynchronous,
                response={"share_token": "abcd1234", "share_url": "https://client.camb.ai/share/abcd1234"},
            )
            self.assertEqual((requests[0].method, requests[0].url.path), ("POST", "/apis/personalize-video-share/42"))
            self.assertEqual(share.share_url, "https://client.camb.ai/share/abcd1234")

    def test_raw_response_exposes_the_http_response(self):
        raw, _ = self.invoke(
            lambda sdk: sdk.personalize_video.with_raw_response.get_personalize_video_result(42),
            asynchronous=False,
            response=RESULT,
        )
        self.assertEqual(raw.headers["content-type"], "application/json")
        self.assertEqual(raw.data.audio_url, RESULT["audio_url"])


if __name__ == "__main__":
    unittest.main()

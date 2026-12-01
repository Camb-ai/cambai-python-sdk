import os
import time

from camb.client import CambAI

client = CambAI(api_key=os.getenv("CAMB_API_KEY"))

created = client.dub.create_personalize_video(
    video_url="https://example.com/explainer.mp4",
    prompt="Explain this to ten-year-olds",
)
print(f">> task_id: {created.task_id}")

while True:
    status = client.dub.get_personalize_video_status(created.task_id)
    print(f">> status: {status.status}")
    if status.status == "SUCCESS":
        break
    if status.status == "ERROR":
        raise RuntimeError(status.exception_reason)
    time.sleep(10)

result = client.dub.get_personalize_video_result(status.run_id)
print(f">> personalized video: {result.video_url}")
print(f">> voiceover audio: {result.audio_url}")

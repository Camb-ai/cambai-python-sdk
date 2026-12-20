import os
import time

from camb.client import CambAI

client = CambAI(api_key=os.environ["CAMB_API_KEY"])
created = client.dub.create_dub(
    video_url="https://example.mp4",  # Replace with an accessible video URL.
    source_language="en-us",
    target_languages=["es-es"],
    mode="agentic",
    prompt="Keep the tone formal. Preserve names.",
)
print(f">> task_id: {created.task_id}")

# Agentic dubs can take minutes, even for short clips.
while True:
    status = client.dub.get_dubbing_status(created.task_id)
    print(f">> status: {status.status}")
    if status.status == "SUCCESS":
        break
    if status.status == "ERROR":
        # Agentic errors include a structured message with side, detail and agent status.
        raise RuntimeError(status.message or status.exception_reason)
    time.sleep(10)

if status.run_id is None:
    raise RuntimeError("Successful dub did not return a run_id")
result = client.dub.get_dubbed_run_info(status.run_id)
print(f">> dubbed result: {result}")

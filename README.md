# Camb.ai Python SDK

<div id="top" align="center">

   ![Banner](assets/banner5_720.jpg)
   <h3>
   <a href="https://camb.ai/"> Camb AI Website </a></h3>

[![PyPI version](https://img.shields.io/pypi/v/camb-sdk.svg?style=flat-square)](https://pypi.org/project/camb-sdk/)  
[![License](https://img.shields.io/pypi/l/camb-sdk.svg?style=flat-square)](https://github.com/Camb-ai/cambai-python-sdk/blob/main/LICENSE)  
[![Build status](https://github.com/Camb-ai/cambai-python-sdk/actions/workflows/python.yml/badge.svg)](https://github.com/Camb-ai/cambai-python-sdk/actions/workflows/python.yml)
</div>


The official Python SDK for interacting with Camb AI's powerful voice and audio generation APIs. Create expressive speech, unique voices, and rich soundscapes with just a few lines of Python.

## ✨ Features

- **Expressive Text-to-Speech**: Convert text into natural-sounding speech across 300+ locales using MARS-X, MARS 8.1, and legacy MARS 8 models.
- **End-to-End & Agentic Dubbing**: Dub videos into multiple languages with voice cloning, custom SRT scripts, and prompt-guided Agentic Dubbing (`mode="agentic"`).
- **Generative Voices**: Create entirely new, unique voices from text prompts and descriptions.
- **Soundscapes from Text**: Generate ambient audio and sound effects from textual descriptions.
- **Transcripts & Subtitles**: Create async transcription/subtitle jobs and export TXT, SRT, or VTT results as raw data or files.
- **Live Transcription**: Stream microphone or file audio over a WebSocket and receive cumulative interim transcripts, word-level timing, and typed events.
- **Realtime Speech-to-Speech Translation**: Stream live speech over a WebSocket and receive real-time translated text and audio.
- **Image Translation**: Localize images and PDFs into any language, with fine-tuning for individual text regions.
- **Video Personalization**: Re-tell a video for a specific audience, re-voiced in the original speakers' voices.
- Access to voice cloning, translation, and more (refer to full API documentation).

## 📦 Installation

Install the SDK using pip, ensure Python 3.9+:

```bash
pip install camb-sdk
```

Or through

```bash
pip install git+https://github.com/Camb-ai/cambai-python-sdk
```

## 🔑 Authentication & Accessing Clients

To use the Camb AI SDK, you'll need an API key. You can authenticate it by:

```python
from camb.client import CambAI, AsyncCambAI

# The SDK automatically reads the CAMB_API_KEY environment variable:
#   export CAMB_API_KEY=your_key_here
#   client = CambAI()

# Or pass the key explicitly:

# Synchronous Client
client = CambAI(api_key="YOUR_CAMB_API_KEY")

# Asynchronous Client
async_client = AsyncCambAI(api_key="YOUR_CAMB_API_KEY")
```

## 🚀 Getting Started: Examples
NOTE: For more examples and full ready to run files refer to the `examples/` directory.

### 1. Text-to-Speech (TTS)

Convert text into spoken audio using one of Camb AI's high-quality voices.

#### Supported Models & Sample Rates

| Model Name | Sample Rate | Locales | Description |
| :--- | :--- | :--- | :--- |
| **`mars-x-instruct`** | **24 kHz** | **145** | **(Recommended for most expressive outputs)** Latest instruction-guided model supporting `user_instructions` and inline expressive tags for style, tone, and delivery control. |
| **`mars-8.1-flash`** | **48 kHz** | **314** | Recommended low-latency Flash model (fastest MARS 8.1; inline CMU phonemes & non-verbal tags). |
| **`mars-8.1-pro`** | **48 kHz** | **314** | High-fidelity Pro model with widest language and accent coverage (inline CMU phonemes & non-verbal tags). |
| **`mars-pro`** *(Deprecated)* | **48 kHz** | **33** | Deprecated — use `mars-8.1-pro` instead. Legacy MARS 8 model retained for backward compatibility (still the server default when `speech_model` is omitted). |
| **`mars-instruct`** *(Deprecated)* | **22.05 kHz** | **145** | Deprecated — use `mars-x-instruct` instead. Legacy MARS 8 instruct model retained for backward compatibility. |
| **`mars-flash`** *(Deprecated)* | **22.05 kHz** (up to 48 kHz) | **33** | Deprecated — use `mars-8.1-flash` instead. Legacy low-latency MARS 8 model retained for backward compatibility. |

#### TTS request options

`client.text_to_speech.tts(...)` accepts the core request fields plus optional controls for model behavior and output format:

| Option | Description |
| :--- | :--- |
| `text` | Text to synthesize. Supports inline expressive tags on `mars-x-instruct` (and deprecated `mars-instruct`) and inline CMU phonemes / non-verbal tags on `mars-8.1-*` models. |
| `language` | BCP-47 locale such as `en-us`. |
| `voice_id` | Voice profile ID from `client.voice_cloning.list_voices()`. |
| `speech_model` | Model to use: `mars-x-instruct` (recommended for most expressive outputs), `mars-8.1-flash` (recommended for low latency), or `mars-8.1-pro`. `mars-pro` (use `mars-8.1-pro`; still the server default when omitted), `mars-instruct` (use `mars-x-instruct`), and `mars-flash` (use `mars-8.1-flash`) are deprecated. |
| `user_instructions` | Adds style, tone, pronunciation, or delivery guidance for the request. Supported with `speech_model="mars-x-instruct"` (and deprecated `mars-instruct`). |
| `output_configuration` | Output settings such as audio format and sample rate. |
| `voice_settings` | Voice behavior controls such as speaking rate, reference enhancement, or accent preservation. |
| `inference_options` | Advanced generation controls supported across MARS 8, MARS 8.1, and MARS-X models. |
| `enhance_named_entities_pronunciation` | Improves pronunciation for names and other named entities when supported. |

```python
response = client.text_to_speech.tts(
    text="[warm, friendly] Great to meet you!",
    voice_id=147320,
    language="en-us",
    speech_model="mars-x-instruct",
    user_instructions="Speak warmly and with enthusiasm.",
    output_configuration=StreamTtsOutputConfiguration(format="wav"),
)
```

#### a) Get an Audio URL or Save to File

```python
from camb.client import CambAI, save_stream_to_file
from camb.types.stream_tts_output_configuration import StreamTtsOutputConfiguration

# Initialize client (ensure API key is set)
client = CambAI(api_key="YOUR_CAMB_API_KEY")

response = client.text_to_speech.tts(
    text="Hello from Camb AI! This is a test of our Text-to-Speech API.",
    voice_id=20303,  # Example voice ID, get from client.voice_cloning.list_voices()
    language="en-us",
    speech_model="mars-8.1-flash",  # options: mars-x-instruct, mars-8.1-flash, mars-8.1-pro
    output_configuration=StreamTtsOutputConfiguration(
        format="mp3"
    )
)

save_stream_to_file(response, "tts_output.mp3")
print("Success! Audio saved to tts_output.mp3")
```

#### b) Async Text-to-Speech

You can also stream audio asynchronously using `AsyncCambAI`.

```python
import asyncio
from camb.client import AsyncCambAI, save_async_stream_to_file
from camb.types.stream_tts_output_configuration import StreamTtsOutputConfiguration

async_client = AsyncCambAI(api_key="YOUR_CAMB_API_KEY")

async def main():
    response = async_client.text_to_speech.tts(
        text="Hello, this is a test of the text to audio streaming capabilities.",
        language="en-us",
        speech_model="mars-8.1-flash",  # options: mars-x-instruct, mars-8.1-flash, mars-8.1-pro
        voice_id=147319,
        output_configuration=StreamTtsOutputConfiguration(
            format="mp3"
        )
    )
    await save_async_stream_to_file(response, "text_to_audio_output.mp3")
    print("Success! Audio saved to text_to_audio_output.mp3")

asyncio.run(main())
```

#### c) Using MARS 8.1 Flash (Low Latency)

For applications requiring fast, low-latency responses, use `mars-8.1-flash` (48 kHz, 314 locales). Legacy `mars-flash` is deprecated in favor of `mars-8.1-flash`.

```python
response = client.text_to_speech.tts(
    text="Hey! I can respond much faster.",
    language="en-us",
    speech_model="mars-8.1-flash",
    voice_id=20303,  # Replace with your voice ID
    output_configuration=StreamTtsOutputConfiguration(
        format="wav"
    )
)
```

#### d) List Available Voices

You can list available voices to find a voice_id that suits your needs:

```python
voices = client.voice_cloning.list_voices()
print(f"Found {len(voices)} voices:")
for voice in voices[:5]:  # Print first 5 as an example
    print(f"  - ID: {voice['id']}, Name: {voice['voice_name']}, Gender: {voice['gender']}, Language: {voice['language']}")
```

### 2. End-to-End Dubbing

Dub videos into different languages with voice cloning and translation capabilities. `transcription_mode` defaults to `fast`; pass `"slow"` when you want a more thorough transcription pass. You can also pass an optional `speech_model` (for example `"mars-x-instruct"`, `"mars-8.1-flash"`, or `"mars-8.1-pro"`) in both agentic and standard modes.

#### Agentic dubbing

Pass `mode="agentic"` to let the dubbing agent translate, voice, review its takes
and render. `prompt` adds direction without replacing the target language, and
optional `speech_model` lets you select the synthesis model:

```python
created = client.dub.create_dub(
    video_url="your_accessible_video_url",
    source_language=1,
    target_languages=[54],
    mode="agentic",
    prompt="Keep the tone formal. Preserve names.",
    # speech_model="mars-8.1-pro",  # optional TTS model override
)
```

Provide `target_language` or `target_languages`; the API returns HTTP 400 if both
are missing in agentic mode. All other existing options keep their meaning.
Omitting `mode` or passing `"standard"` keeps the standard pipeline. `prompt` is
ignored in standard mode. Omitted `mode`, `prompt`, and `speech_model` are not sent.

The response still contains `task_id`, with an `agent_` prefix for agentic work.
Poll `client.dub.get_dubbing_status(created.task_id)` until `SUCCESS` or `ERROR`.
Agentic dubs can take minutes even for short clips. `run_id` appears after run
creation; fetch `client.dub.get_dubbed_run_info(status.run_id)` only on success.
An error's `message` can be an object containing `side`, `detail` and `agent`
status, rather than a string. See [agentic_dubbing.py](examples/agentic_dubbing.py)
for the complete create, poll and result flow.

#### Standard dubbing

```python
import time
from camb.types.language_enums import Languages

result = client.dub.create_dub(
    video_url="your_accessible_video_url",
    source_language=Languages.EN_US,  # English (Or Check client.languages.get_source_languages())
    target_languages=[Languages.HI_IN],  # list of Languages like [Languages.HI_IN, Languages.FR_FR] or if you want single language then can use target_language=Languages.HI_IN
    transcription_mode="fast",  # fast (default) or slow for a more thorough transcription pass
    # speech_model="mars-8.1-pro",  # optional TTS model override
)
task_id = result.task_id
print(f"Dub Task created with ID: {task_id}")
while True:
    status_response = client.dub.get_dubbing_status(task_id=task_id)
    print(f"Current Status: {status_response.status}")
    if status_response.status == "SUCCESS":
        dubbed_run_info = client.dub.get_dubbed_run_info(status_response.run_id)
        print(f"Dubbed Video URL: {dubbed_run_info.audio_url}")
        print(f"Transcript: {dubbed_run_info.transcript}")
        print(f"Video URL: {dubbed_run_info.video_url}")
        break
    time.sleep(5)
```

#### Use your own SRT transcript or translation

Pass SRT file contents in `source_transcript` and/or `target_transcripts`:

```python
from pathlib import Path
from camb import DubSRTInput, DubTargetSRTInput
from camb.client import CambAI
from camb.types.language_enums import Languages

client = CambAI()  # reads CAMB_API_KEY
result = client.dub.create_dub(
    video_url="https://example.com/video.mp4",
    source_language=Languages.EN_US,
    target_languages=[Languages.ES_ES],
    source_transcript=DubSRTInput(
        content=Path("original.srt").read_text(encoding="utf-8"),
    ),
    target_transcripts=[
        DubTargetSRTInput(
            language=Languages.ES_ES,
            content=Path("spanish.srt").read_text(encoding="utf-8"),
        )
    ],
)
print(result.task_id)
```

Plain dictionaries also work: `source_transcript={"format": "srt", "content": srt_text}`
and `target_transcripts=[{"language": Languages.ES_ES, "format": "srt", "content": translated_srt}]`.
`format` defaults to `"srt"`. Send the text itself, not a filename, URL, base64
string, or segment array. Translation languages accept locale tags or numeric IDs.

Both fields are optional. The same arguments work with `AsyncCambAI.dub.create_dub`
and the sync/async raw method `dub.with_raw_response.end_to_end_dubbing`.
Omitting the fields preserves the automatic dubbing flow.

The API parses SRT with the `srt` library, requires at least one parsed cue, and
enforces 2 MiB UTF-8 per script, 10 MiB combined, and at most 100 target scripts.
Translation languages must be unique and among the requested targets. Overlapping
and out-of-order cues are accepted; the SDK adds no cue-level checks. Server
validation failures raise `camb.errors.UnprocessableEntityError` with status 422
and the API's field details in `exception.body.detail`.

### 3. Text-to-Voice (Generative Voice)

Create completely new and unique voices from a textual description of the desired voice characteristics.

```python
from camb.client import CambAI

# Initialize client
client = CambAI(api_key="YOUR_CAMB_API_KEY")

try:
    print("Generating a new voice and speech...")
    # Returns 3 sample URLs
    result = client.text_to_voice.create_text_to_voice(
        text="Crafting a truly unique and captivating voice that carries a subtle air of mystery, depth, and gentle warmth.",
        voice_description="A smooth, rich baritone voice layered with a soft echo, ideal for immersive storytelling and emotional depth.",
    )
    print(result)

except Exception as e:
    print(f"Exception when calling text_to_voice: {e}\n")
```

### 4. Text-to-Audio (Sound Generation)

Generate sound effects or ambient audio from a descriptive prompt.

```python
from camb.client import save_stream_to_file
import time

response = client.text_to_audio.create_text_to_audio(
    prompt="A gentle breeze rustling through autumn leaves in a quiet forest.",
    duration=10,
    audio_type="sound"
)
task_id = response.task_id
if task_id:
    while True:
        status = client.text_to_audio.get_text_to_audio_status(task_id=task_id)
        if status.status == "SUCCESS":
            result = client.text_to_audio.get_text_to_audio_result(status.run_id)
            save_stream_to_file(result, "sound_effect.mp3")
            print("Success! Sound effect saved to sound_effect.mp3")
            break
        time.sleep(2)
```

### 5. Transcription and Subtitles

Create transcription and subtitle jobs with formatting controls. You can pass
`SubtitleFormattingOptions` or a plain dict.

```python
from camb.types.language_enums import Languages
from camb.types.subtitle_formatting_options import SubtitleFormattingOptions

transcription = client.transcription.create_transcription(
    language=Languages.EN_US,
    media_url="https://example.com/video.mp4",
    formatting_options=SubtitleFormattingOptions(
        max_segment_duration_in_seconds=6,
        max_characters_in_segment=42,
    ),
)
print(f"Transcription task: {transcription.task_id}")

transcription_with_dict = client.transcription.create_transcription(
    language=Languages.EN_US,
    media_url="https://example.com/video.mp4",
    formatting_options={"max_reading_speed_in_cps": 18},
)
```

Generate subtitles for one or more target languages, then poll, fetch, or export
the result. Subtitle create requires a media URL (local file upload is not supported).

```python
import time

from camb.types.language_enums import Languages
from camb.types.subtitle_formatting_options import SubtitleFormattingOptions

subtitle = client.subtitles.create_subtitle(
    source_language=Languages.EN_US,
    target_languages=[Languages.ES_ES, Languages.FR_FR],
    media_url="https://example.com/video.mp4",
    formatting_options=SubtitleFormattingOptions(
        min_segment_duration_in_seconds=1,
        max_characters_in_segment=42,
    ),
)

while True:
    status = client.subtitles.get_subtitle_task_status(task_id=subtitle.task_id)
    if status.status == "SUCCESS":
        break
    time.sleep(5)

result = client.subtitles.get_subtitle_result(status.run_id)
spanish_result = client.subtitles.get_subtitle_result_for_language(
    status.run_id,
    Languages.ES_ES,
)

srt_file = client.subtitles.get_subtitle_result_for_language(
    status.run_id,
    Languages.ES_ES,
    format_type="srt",
    data_type="file",
)
```

#### Transcription audio cleaning and automatic language detection

Transcription accepts `run_audio_cleaning` (default true). Set it to false for clean speech to skip source separation; media preparation still runs, including when requesting subtitle formatting. Pass `language="auto"` to use automatic language detection. Dubbing, subtitles, translation, translated TTS, and project-setup language inputs also accept locale strings and `"auto"`; use a concrete target language when requesting translation. Numeric language IDs remain supported.

#### Choosing transcription mode and audio options

```python
from camb.client import CambAI

client = CambAI()  # Set CAMB_API_KEY in your environment.
job = client.transcription.create_transcription(
    media_url="https://example.com/meeting.mp3",
    language="auto",               # Or a locale such as "en-us".
    transcription_mode="fast",     # Change to "slow" for the slower accuracy-oriented mode.
    run_audio_cleaning=True,        # False skips source separation for clean speech.
    include_music_in_fg=True,       # Only applies when audio cleaning is enabled.
    formatting_options={           # Optional subtitle segmentation rules.
        "max_segment_duration_in_seconds": 6,
        "max_characters_in_segment": 42,
    },
)
print(job.task_id)
```

`fast` is the default. `slow` takes longer and may improve accuracy. Both modes
include diarization. Disabling cleaning still extracts/decodes the media; it does
not disable diarization. For clean speech, set `run_audio_cleaning=False`.

Edit the URL and options directly in [transcription.py](examples/transcription.py),
then run it to submit, poll, and print the result:

```bash
export CAMB_API_KEY="YOUR_API_KEY"
python examples/transcription.py
```

The script defaults to fast mode with audio cleaning and music inclusion disabled.
Add `transcription_mode="slow"` to choose slow mode. Each run creates one job.

#### Transcription API parity

The transcription client covers all four routes: `POST /apis/transcribe`,
`GET /apis/transcribe/{task_id}`, `GET /apis/transcription-result/{run_id}`,
and `POST /apis/transcription-results`.

| Create input | Behavior |
| --- | --- |
| `language` | Required numeric ID, locale string, or `"auto"` |
| `media_file`, `media_url` | Upload or media URL; supply at least one media source |
| `file`, `audio_url` | Deprecated upload/URL aliases retained for compatibility |
| `project_name`, `project_description`, `folder_id` | Optional project metadata |
| `transcription_mode` | `"fast"` by default; also accepts `"slow"` |
| `run_audio_cleaning` | Defaults to true; false skips source separation |
| `include_music_in_fg` | Defaults to true; keeps music in foreground during separation; no effect when cleaning is false |
| `formatting_options` | Optional options object or JSON string, serialized as a multipart field |

Formatting supports all five API fields: `max_segment_duration_in_seconds`,
`min_segment_duration_in_seconds`, `max_characters_in_segment`,
`max_reading_speed_in_cps`, and `min_gap_between_segments_in_frames`.
Omitted rules use backend defaults; Python also accepts `SubtitleFormattingOptions`.

A single result requires a run ID. Omit both `format_type` and `data_type` for
structured segments (`start`, `end`, `text`, `speaker`). Request `srt`, `vtt`, or
`txt` with `file` or `raw_data` for an exported transcript. If only one export
option is specified, the other defaults to `txt` or `file`, respectively.
Bulk results send `run_ids` in JSON and return a mapping of run IDs to structured
transcripts.

Historical query arguments `run_id` on create/status/bulk and
`word_level_timestamps` on result retrieval are deprecated compatibility no-ops:
they remain callable but are not sent because the API does not support them.
This does not affect the required run ID in the single-result path.

Parity was audited against the client-microservice transcription router and its
companion audio-cleaning PR (#4092). Wire tests cover normal/raw responses,
all inputs, defaults and explicit false values, upload aliases,
formatting serialization, status, structured/export results, and bulk requests.

### 6. Live Transcription (Streaming WebSocket)

Stream audio over a single WebSocket and receive cumulative interim
transcripts, word-level timing, and typed events. The session exposes a
microphone helper, a file source for tests, and the same `on(event)`
dispatcher in both SDKs.

```python
import asyncio
import os

from camb.client import CambAI
from camb.live_transcription import Microphone, ServerMessageType


async def main():
    client = CambAI(api_key=os.environ["CAMB_API_KEY"])
    session = await client.live_transcription.connect(
        model="boli-v5",
        language="en-us",
        sample_rate=16000,
    )

    @session.on(ServerMessageType.RESULTS)
    def _(msg):
        # Cumulative transcript: replace the previous interim rather
        # than concatenating successive Results events.
        print(f"\r{msg.transcript}", end="", flush=True)

    @session.on(ServerMessageType.CLOSED)
    def _(info):
        print(f"\nClosed: code={info.code} reason={info.reason!r}")

    async with session:
        mic = Microphone(sample_rate=16000, chunk_size=1600)
        await session.stream_audio(mic)


asyncio.run(main())
```

Prefer streaming a file (no audio device dependency)? See
[`examples/live_transcription_file.py`](examples/live_transcription_file.py).
For the full event catalog (`Ready`, `Results`, `Final`, `Error`,
`Closed`), configuration options, and extensibility notes, see the
[Live Transcription tutorial](https://docs.camb.ai/tutorials/live-transcription-with-sdk)
and [SDK guide](https://docs.camb.ai/sdk-guides/live-transcription).

### 7. Realtime Speech-to-Speech Translation (Streaming WebSocket)

Speak (or stream a file) in one language and receive the translation as live
text and synthesized speech over a single WebSocket. Audio is PCM16 mono at
24 kHz in both directions.

```python
import asyncio
import os

from camb.client import CambAI
from camb.live_transcription import Microphone
from camb.realtime import ServerEventType


async def main():
    client = CambAI(api_key=os.environ["CAMB_API_KEY"])
    session = await client.realtime.connect(
        source_language="en-us",
        target_language="de-de",
    )

    @session.on(ServerEventType.TEXT_DONE)
    def _(event):
        print(f"[translation] {event.text}")

    @session.on(ServerEventType.AUDIO_DELTA)
    def _(event):
        ...  # event.data is raw PCM16 mono 24 kHz — play it through your speakers

    async with session:
        await session.wait_until_ready()
        mic = Microphone(sample_rate=24000, chunk_size=2400)
        await session.stream_audio(mic)


asyncio.run(main())
```

Sessions run in one of two modes, chosen with `mode`:

```python
session = await client.realtime.connect(
    source_language="en-us",
    target_language="de-de",
    mode="slow",  # "fast" (default) or "slow"
)
```

`"fast"` accepts audio almost immediately and translates with the lowest latency, but supports
fewer languages. `"slow"` supports the full language list and translates more accurately, at the
cost of a 30s+ cold boot before the session is ready — `wait_until_ready()` covers that wait.

`mode` replaced a `model` argument that took engine codenames. Both are still accepted, so existing
code keeps working: `model="iris"` resolves to `mode="fast"`, and `"lilac"`/`"violet"`/`"orchid"`
resolve to `"slow"`, each with a `DeprecationWarning`. Note the default changed — it was `"lilac"`,
whose language coverage matches today's `"slow"`. If you never passed `model` and translate a pair
outside `"fast"`'s narrower set, pass `mode="slow"` explicitly.

By default the translation is synthesized with a built-in voice for the target
language. Pass `voice_id` to use one of your cloned voices instead (get the ID
from `client.voice_cloning.list_voices()`):

```python
session = await client.realtime.connect(
    source_language="en-us",
    target_language="de-de",
    voice_id=147320,  # one of your cloned voices
)
```

For the most natural-sounding results, choose a voice whose reference language
matches `target_language`.

#### Detecting the source language automatically

In `"slow"` mode, pass `source_language="auto"` and the server detects what the speaker is saying,
reporting each change as a `SOURCE_LANGUAGE_CHANGED` event. The target language may be omitted
(the session then transcribes without translating) and changed at any time:

```python
session = await client.realtime.connect(mode="slow", source_language="auto")

@session.on(ServerEventType.SOURCE_LANGUAGE_CHANGED)
async def _(event):
    print(f"now speaking {event.language}")

await session.update_languages(target_language="de-de")
```

For a call, open both directions as a pair. Each session detects its own source language and the
pair sets it as the other session's target, so each side hears the other in its own language:

```python
pair = await client.realtime.connect_session_pair(mode="slow")
async with pair:
    await pair.wait_until_ready()
    await asyncio.gather(
        pair.local_speaker_session.stream_audio(microphone),
        pair.other_party_session.stream_audio(call_audio),
    )
```

The local speaker's session only switches language after sustained speech, so the other party heard
through your loudspeakers cannot switch it. When it hears its own target language for a while, it
sends `SOURCE_LANGUAGE_SWITCH_CONFIRMATION_REQUESTED` instead of switching; confirm with
`update_languages(source_language=event.language)`, or ignore it.

Runnable examples:
[`examples/realtime_translation_microphone.py`](examples/realtime_translation_microphone.py)
(mic in, translated speech out) and
[`examples/realtime_translation_file.py`](examples/realtime_translation_file.py)
(WAV in, translated WAV out — no audio device needed). For the full event
list and configuration, see the
[Realtime Speech Translation tutorial](https://docs.camb.ai/tutorials/realtime-translation-with-sdk)
and the [WebSocket API reference](https://docs.camb.ai/api-reference/websockets/realtime).

### 8. Image Translation

Localize images and PDFs into any language, then fine-tune individual text regions.

```python
import time

from camb.types.language_enums import Languages

created = client.image_translation.create_image_translation(
    source_language=Languages.EN_US,
    target_languages=[Languages.ES_ES, Languages.FR_FR],
    media_url="https://example.com/poster.png",
)

while True:
    status = client.image_translation.get_image_translation_status(created.task_id)
    if status.status == "SUCCESS":
        break
    time.sleep(5)

project = client.image_translation.get_image_translation_project(created.run_id)
result = client.image_translation.get_image_translation_result(created.run_id)
print(result.download_url)
```

After fine-tuning a region, export and download the updated images.

```python
ft = client.image_translation.fine_tune_image_translation(
    run_id=created.run_id,
    target_language_id=Languages.ES_ES,
    region_id=project.pages[0].regions[0].region_id,
    prompt="Use a bolder font and make the text color more vibrant",
)
exported = client.image_translation.export_image_translation(run_id=created.run_id)
result = client.image_translation.get_image_translation_result(created.run_id)
print(result.download_url)
```

Pass `export_format="PDF"` on create or export for a ZIP of per-language PDFs.
Omit it, or pass `"ZIP"`, for the default ZIP of page images.

```python
exported = client.image_translation.export_image_translation(
    run_id=created.run_id,
    export_format="PDF",
)
```

See [`examples/image_translation.py`](examples/image_translation.py) for a complete example.

### 9. Video Personalization

Re-tell a video for a specific audience: the same facts, speakers and timing, phrased for the people you name in the prompt.

Pass either `video_url` for a public link or `file_id` for a video uploaded through the Files API.

```python
import time

created = client.personalize.create_video(
    video_url="https://example.com/explainer.mp4",
    prompt="Explain this to ten-year-olds",
)

while True:
    status = client.personalize.get_status(created.task_id)
    if status.status == "SUCCESS":
        break
    time.sleep(10)

result = client.personalize.get_result(status.run_id)
print(result.video_url)

share = client.personalize.share_video(status.run_id)
print(share.share_url)

for run in client.personalize.list_runs(limit=20).runs:
    print(run.run_id, run.status, run.progress_pct, run.title)
```

## ⚙️ Advanced Usage & Other Features

The Camb AI SDK offers a wide range of capabilities beyond these examples, including:

- Voice Cloning
- Translations
- Translated TTS
- Audio Dubbing
- [Transcription](https://docs.camb.ai/tutorials/transcription-with-sdk) (async file/URL jobs) and [Subtitles](https://docs.camb.ai/tutorials/subtitles-with-sdk) (media URL jobs) with TXT/SRT/VTT exports (see Example 5 above)
- Live Transcription (streaming WebSocket — see Example 6 above)
- Realtime Speech-to-Speech Translation (streaming WebSocket — see Example 7 above)
- And more!

Please refer to [examples](examples/) for direct runnable examples and Official Camb AI API Documentation for a comprehensive list of features and advanced usage patterns.

### Polling task status

Long-running workflows (dubbing, transcription, subtitles, text-to-audio)
expose their progress through a status endpoint returning
`SUCCESS` / `PENDING` / `ERROR`. Instead of hand-writing the polling loop,
use the helpers in `camb.polling`:

```python
from camb.polling import PollTimeoutError, poll_dubbing

status = poll_dubbing(client.dub, task_id=task_id, interval=5, timeout=600)
result = client.dub.get_dubbed_run_info(status.run_id)
```

- `poll_dubbing(client.dub, task_id, ...)` / `poll_transcription(client.transcription, ...)` /
  `poll_subtitle(client.subtitles, ...)` / `poll_text_to_audio(client.text_to_audio, ...)`
- Async equivalents `apoll_*` for the `Async*` clients
- `status` is the `SUCCESS` status object; use `status.run_id` to fetch the result
- Raises `PollFailureError` immediately if the task reports `ERROR`, and
  `PollTimeoutError` if it does not succeed within `timeout` (`None` polls forever)

## 📖 Examples

Check out the `examples/` directory for complete, runnable examples:

- `async_tts_call.py` - Async text-to-speech example
- `agentic_dubbing.py` - Agentic video dubbing workflow (`mode="agentic"`)
- `perform_dubbing.py` - End-to-end video dubbing workflow
- `text_to_audio.py` - Sound generation example
- `transcription.py` - Select fast/slow mode, audio cleaning, music handling, and automatic language detection
- `transcription_formatting.py` - Async transcription with formatting options and TXT/SRT/VTT exports
- `subtitles.py` - Subtitle job creation, polling, and language-specific TXT/SRT/VTT exports
- `live_transcription_microphone.py` - Stream microphone audio over the WebSocket
- `live_transcription_file.py` - Stream a local audio file over the WebSocket
- `realtime_translation_microphone.py` - Realtime speech translation from microphone input
- `realtime_translation_file.py` - Realtime speech translation from file input
- `image_translation.py` - Translate an image, fine-tune a region, and download the results
- `personalize_video.py` - Personalize a video for an audience and download the result
- `translation.py` - Text translation workflow
- `baseten_provider_example.py` - Using custom hosting providers

## Custom Hosting Providers (Baseten, Vertex)

### Baseten

To deploy the model from Baseten, see https://app.baseten.co/deploy/mars8-flash and configure the client as below. Baseten accepts `"mars-8.1-flash"` or omitted (deprecated `"mars-pro"` and `"mars-flash"` remain accepted for backward compatibility):

```python
import base64
from camb.client import CambAI

client_baseten = CambAI(
    tts_provider="baseten",
    provider_params={
        "api_key": "YOUR_BASETEN_API_KEY",
        "mars_url": "YOUR_BASETEN_URL"
    }
)

# Call TTS with Baseten (accepts "mars-8.1-flash" or omitted)
client_baseten.text_to_speech.tts(
    text="Hello World and my dear friends",
    language="en-us",
    speech_model="mars-8.1-flash",
    request_options={
        "additional_body_parameters": {
            "reference_audio": base64.b64encode(open("audio.wav", "rb").read()).decode("utf-8"),  # also supports public/signed URLs
            "reference_language": "en-us"  # required
        },
        "timeout_in_seconds": 300
    }
)
```

### Vertex Support (In Progress)

```python
client_with_provider = CambAI(
    tts_provider="vertex",
    provider_params={"project_id": "my-project", "location": "us-central1"}
)
```

## License

This project is licensed under the MIT License - see the LICENSE file for details.

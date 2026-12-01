import typing

import pydantic

from ..core.pydantic_utilities import IS_PYDANTIC_V2, UniversalBaseModel


class PersonalizeVideoResult(UniversalBaseModel):
    status: typing.Literal["queued", "processing", "completed", "failed"]
    video_url: typing.Optional[str] = None
    audio_url: typing.Optional[str] = None
    original_video_url: typing.Optional[str] = None

    if IS_PYDANTIC_V2:
        model_config: typing.ClassVar[pydantic.ConfigDict] = pydantic.ConfigDict(extra="allow", frozen=True)  # type: ignore # Pydantic v2
    else:

        class Config:
            frozen = True
            smart_union = True
            extra = pydantic.Extra.allow

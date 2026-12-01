import datetime as dt
import typing

import pydantic

from ..core.pydantic_utilities import IS_PYDANTIC_V2, UniversalBaseModel


class PersonalizeVideoRunSummary(UniversalBaseModel):
    run_id: int
    title: str
    prompt: typing.Optional[str] = None
    status: typing.Literal["queued", "processing", "completed", "failed"]
    progress_pct: int
    stage: str
    duration_secs: typing.Optional[float] = None
    source_language: typing.Optional[str] = None
    target_language: typing.Optional[str] = None
    keep_music: bool = True
    created_at: typing.Optional[dt.datetime] = None

    if IS_PYDANTIC_V2:
        model_config: typing.ClassVar[pydantic.ConfigDict] = pydantic.ConfigDict(extra="allow", frozen=True)  # type: ignore # Pydantic v2
    else:

        class Config:
            frozen = True
            smart_union = True
            extra = pydantic.Extra.allow

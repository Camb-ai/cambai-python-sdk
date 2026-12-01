import typing
from json.decoder import JSONDecodeError

from ..core.api_error import ApiError
from ..core.client_wrapper import AsyncClientWrapper, SyncClientWrapper
from ..core.http_response import AsyncHttpResponse, HttpResponse
from ..core.jsonable_encoder import jsonable_encoder
from ..core.pydantic_utilities import parse_obj_as
from ..core.request_options import RequestOptions
from ..errors.unprocessable_entity_error import UnprocessableEntityError
from ..types.http_validation_error import HttpValidationError
from ..types.orchestrator_pipeline_call_result import OrchestratorPipelineCallResult
from ..types.orchestrator_pipeline_result import OrchestratorPipelineResult
from ..types.personalize_video_result import PersonalizeVideoResult
from ..types.personalize_video_runs_out import PersonalizeVideoRunsOut
from ..types.personalize_video_share_out import PersonalizeVideoShareOut

OMIT = typing.cast(typing.Any, ...)

T = typing.TypeVar("T")


def _parse(response: typing.Any, type_: typing.Type[T]) -> T:
    try:
        if 200 <= response.status_code < 300:
            return typing.cast(T, parse_obj_as(type_=type_, object_=response.json()))  # type: ignore
        if response.status_code == 422:
            raise UnprocessableEntityError(
                headers=dict(response.headers),
                body=typing.cast(
                    HttpValidationError,
                    parse_obj_as(type_=HttpValidationError, object_=response.json()),  # type: ignore
                ),
            )
        response_json = response.json()
    except JSONDecodeError:
        raise ApiError(status_code=response.status_code, headers=dict(response.headers), body=response.text)
    raise ApiError(status_code=response.status_code, headers=dict(response.headers), body=response_json)


def _create_body(
    video_url: str,
    prompt: str,
    keep_music: typing.Optional[bool],
    project_name: typing.Optional[str],
    folder_id: typing.Optional[int],
) -> typing.Dict[str, typing.Any]:
    return {
        "video_url": video_url,
        "prompt": prompt,
        "keep_music": keep_music,
        "project_name": project_name,
        "folder_id": folder_id,
    }


class RawPersonalizeVideoClient:
    def __init__(self, *, client_wrapper: SyncClientWrapper):
        self._client_wrapper = client_wrapper

    def create_personalize_video(
        self,
        *,
        video_url: str,
        prompt: str,
        keep_music: typing.Optional[bool] = OMIT,
        project_name: typing.Optional[str] = OMIT,
        folder_id: typing.Optional[int] = OMIT,
        request_options: typing.Optional[RequestOptions] = None,
    ) -> HttpResponse[OrchestratorPipelineCallResult]:
        _response = self._client_wrapper.httpx_client.request(
            "personalize-video",
            method="POST",
            json=_create_body(video_url, prompt, keep_music, project_name, folder_id),
            headers={"content-type": "application/json"},
            request_options=request_options,
            omit=OMIT,
        )
        return HttpResponse(response=_response, data=_parse(_response, OrchestratorPipelineCallResult))

    def get_personalize_video_status(
        self, task_id: str, *, request_options: typing.Optional[RequestOptions] = None
    ) -> HttpResponse[OrchestratorPipelineResult]:
        _response = self._client_wrapper.httpx_client.request(
            f"personalize-video/{jsonable_encoder(task_id)}", method="GET", request_options=request_options
        )
        return HttpResponse(response=_response, data=_parse(_response, OrchestratorPipelineResult))

    def get_personalize_video_result(
        self, run_id: int, *, request_options: typing.Optional[RequestOptions] = None
    ) -> HttpResponse[PersonalizeVideoResult]:
        _response = self._client_wrapper.httpx_client.request(
            f"personalize-video-result/{jsonable_encoder(run_id)}", method="GET", request_options=request_options
        )
        return HttpResponse(response=_response, data=_parse(_response, PersonalizeVideoResult))

    def list_personalize_video_runs(
        self,
        *,
        limit: typing.Optional[int] = None,
        offset: typing.Optional[int] = None,
        request_options: typing.Optional[RequestOptions] = None,
    ) -> HttpResponse[PersonalizeVideoRunsOut]:
        _response = self._client_wrapper.httpx_client.request(
            "personalize-video-runs",
            method="GET",
            params={"limit": limit, "offset": offset},
            request_options=request_options,
        )
        return HttpResponse(response=_response, data=_parse(_response, PersonalizeVideoRunsOut))

    def create_personalize_video_share(
        self, run_id: int, *, request_options: typing.Optional[RequestOptions] = None
    ) -> HttpResponse[PersonalizeVideoShareOut]:
        _response = self._client_wrapper.httpx_client.request(
            f"personalize-video-share/{jsonable_encoder(run_id)}", method="POST", request_options=request_options
        )
        return HttpResponse(response=_response, data=_parse(_response, PersonalizeVideoShareOut))


class AsyncRawPersonalizeVideoClient:
    def __init__(self, *, client_wrapper: AsyncClientWrapper):
        self._client_wrapper = client_wrapper

    async def create_personalize_video(
        self,
        *,
        video_url: str,
        prompt: str,
        keep_music: typing.Optional[bool] = OMIT,
        project_name: typing.Optional[str] = OMIT,
        folder_id: typing.Optional[int] = OMIT,
        request_options: typing.Optional[RequestOptions] = None,
    ) -> AsyncHttpResponse[OrchestratorPipelineCallResult]:
        _response = await self._client_wrapper.httpx_client.request(
            "personalize-video",
            method="POST",
            json=_create_body(video_url, prompt, keep_music, project_name, folder_id),
            headers={"content-type": "application/json"},
            request_options=request_options,
            omit=OMIT,
        )
        return AsyncHttpResponse(response=_response, data=_parse(_response, OrchestratorPipelineCallResult))

    async def get_personalize_video_status(
        self, task_id: str, *, request_options: typing.Optional[RequestOptions] = None
    ) -> AsyncHttpResponse[OrchestratorPipelineResult]:
        _response = await self._client_wrapper.httpx_client.request(
            f"personalize-video/{jsonable_encoder(task_id)}", method="GET", request_options=request_options
        )
        return AsyncHttpResponse(response=_response, data=_parse(_response, OrchestratorPipelineResult))

    async def get_personalize_video_result(
        self, run_id: int, *, request_options: typing.Optional[RequestOptions] = None
    ) -> AsyncHttpResponse[PersonalizeVideoResult]:
        _response = await self._client_wrapper.httpx_client.request(
            f"personalize-video-result/{jsonable_encoder(run_id)}", method="GET", request_options=request_options
        )
        return AsyncHttpResponse(response=_response, data=_parse(_response, PersonalizeVideoResult))

    async def list_personalize_video_runs(
        self,
        *,
        limit: typing.Optional[int] = None,
        offset: typing.Optional[int] = None,
        request_options: typing.Optional[RequestOptions] = None,
    ) -> AsyncHttpResponse[PersonalizeVideoRunsOut]:
        _response = await self._client_wrapper.httpx_client.request(
            "personalize-video-runs",
            method="GET",
            params={"limit": limit, "offset": offset},
            request_options=request_options,
        )
        return AsyncHttpResponse(response=_response, data=_parse(_response, PersonalizeVideoRunsOut))

    async def create_personalize_video_share(
        self, run_id: int, *, request_options: typing.Optional[RequestOptions] = None
    ) -> AsyncHttpResponse[PersonalizeVideoShareOut]:
        _response = await self._client_wrapper.httpx_client.request(
            f"personalize-video-share/{jsonable_encoder(run_id)}", method="POST", request_options=request_options
        )
        return AsyncHttpResponse(response=_response, data=_parse(_response, PersonalizeVideoShareOut))

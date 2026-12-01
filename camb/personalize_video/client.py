import typing

from ..core.client_wrapper import AsyncClientWrapper, SyncClientWrapper
from ..core.request_options import RequestOptions
from ..types.orchestrator_pipeline_call_result import OrchestratorPipelineCallResult
from ..types.orchestrator_pipeline_result import OrchestratorPipelineResult
from ..types.personalize_video_result import PersonalizeVideoResult
from .raw_client import AsyncRawPersonalizeVideoClient, RawPersonalizeVideoClient

OMIT = typing.cast(typing.Any, ...)


class PersonalizeVideoClient:
    def __init__(self, *, client_wrapper: SyncClientWrapper):
        self._raw_client = RawPersonalizeVideoClient(client_wrapper=client_wrapper)

    @property
    def with_raw_response(self) -> RawPersonalizeVideoClient:
        return self._raw_client

    def create_personalize_video(
        self,
        *,
        video_url: str,
        prompt: str,
        keep_music: typing.Optional[bool] = OMIT,
        project_name: typing.Optional[str] = OMIT,
        folder_id: typing.Optional[int] = OMIT,
        request_options: typing.Optional[RequestOptions] = None,
    ) -> OrchestratorPipelineCallResult:
        return self._raw_client.create_personalize_video(
            video_url=video_url,
            prompt=prompt,
            keep_music=keep_music,
            project_name=project_name,
            folder_id=folder_id,
            request_options=request_options,
        ).data

    def get_personalize_video_status(
        self, task_id: str, *, request_options: typing.Optional[RequestOptions] = None
    ) -> OrchestratorPipelineResult:
        return self._raw_client.get_personalize_video_status(task_id, request_options=request_options).data

    def get_personalize_video_result(
        self, run_id: int, *, request_options: typing.Optional[RequestOptions] = None
    ) -> PersonalizeVideoResult:
        return self._raw_client.get_personalize_video_result(run_id, request_options=request_options).data


class AsyncPersonalizeVideoClient:
    def __init__(self, *, client_wrapper: AsyncClientWrapper):
        self._raw_client = AsyncRawPersonalizeVideoClient(client_wrapper=client_wrapper)

    @property
    def with_raw_response(self) -> AsyncRawPersonalizeVideoClient:
        return self._raw_client

    async def create_personalize_video(
        self,
        *,
        video_url: str,
        prompt: str,
        keep_music: typing.Optional[bool] = OMIT,
        project_name: typing.Optional[str] = OMIT,
        folder_id: typing.Optional[int] = OMIT,
        request_options: typing.Optional[RequestOptions] = None,
    ) -> OrchestratorPipelineCallResult:
        _response = await self._raw_client.create_personalize_video(
            video_url=video_url,
            prompt=prompt,
            keep_music=keep_music,
            project_name=project_name,
            folder_id=folder_id,
            request_options=request_options,
        )
        return _response.data

    async def get_personalize_video_status(
        self, task_id: str, *, request_options: typing.Optional[RequestOptions] = None
    ) -> OrchestratorPipelineResult:
        _response = await self._raw_client.get_personalize_video_status(task_id, request_options=request_options)
        return _response.data

    async def get_personalize_video_result(
        self, run_id: int, *, request_options: typing.Optional[RequestOptions] = None
    ) -> PersonalizeVideoResult:
        _response = await self._raw_client.get_personalize_video_result(run_id, request_options=request_options)
        return _response.data

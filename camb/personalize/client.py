import typing

from ..core.client_wrapper import AsyncClientWrapper, SyncClientWrapper
from ..core.request_options import RequestOptions
from ..types.orchestrator_pipeline_call_result import OrchestratorPipelineCallResult
from ..types.orchestrator_pipeline_result import OrchestratorPipelineResult
from ..types.personalize_video_result import PersonalizeVideoResult
from ..types.personalize_video_runs_out import PersonalizeVideoRunsOut
from ..types.personalize_video_share_out import PersonalizeVideoShareOut
from .raw_client import AsyncRawPersonalizeClient, RawPersonalizeClient

# this is used as the default value for optional parameters
OMIT = typing.cast(typing.Any, ...)


class PersonalizeClient:
    def __init__(self, *, client_wrapper: SyncClientWrapper):
        self._raw_client = RawPersonalizeClient(client_wrapper=client_wrapper)

    @property
    def with_raw_response(self) -> RawPersonalizeClient:
        return self._raw_client

    def create_video(
        self,
        *,
        prompt: str,
        video_url: typing.Optional[str] = OMIT,
        file_id: typing.Optional[str] = OMIT,
        keep_music: typing.Optional[bool] = OMIT,
        project_name: typing.Optional[str] = OMIT,
        folder_id: typing.Optional[int] = OMIT,
        request_options: typing.Optional[RequestOptions] = None,
    ) -> OrchestratorPipelineCallResult:
        return self._raw_client.create_video(
            prompt=prompt,
            video_url=video_url,
            file_id=file_id,
            keep_music=keep_music,
            project_name=project_name,
            folder_id=folder_id,
            request_options=request_options,
        ).data

    def get_status(
        self, task_id: str, *, request_options: typing.Optional[RequestOptions] = None
    ) -> OrchestratorPipelineResult:
        return self._raw_client.get_status(task_id, request_options=request_options).data

    def get_result(
        self, run_id: int, *, request_options: typing.Optional[RequestOptions] = None
    ) -> PersonalizeVideoResult:
        return self._raw_client.get_result(run_id, request_options=request_options).data

    def list_runs(
        self,
        *,
        limit: typing.Optional[int] = None,
        offset: typing.Optional[int] = None,
        request_options: typing.Optional[RequestOptions] = None,
    ) -> PersonalizeVideoRunsOut:
        return self._raw_client.list_runs(
            limit=limit, offset=offset, request_options=request_options
        ).data

    def share_video(
        self, run_id: int, *, request_options: typing.Optional[RequestOptions] = None
    ) -> PersonalizeVideoShareOut:
        return self._raw_client.share_video(run_id, request_options=request_options).data


class AsyncPersonalizeClient:
    def __init__(self, *, client_wrapper: AsyncClientWrapper):
        self._raw_client = AsyncRawPersonalizeClient(client_wrapper=client_wrapper)

    @property
    def with_raw_response(self) -> AsyncRawPersonalizeClient:
        return self._raw_client

    async def create_video(
        self,
        *,
        prompt: str,
        video_url: typing.Optional[str] = OMIT,
        file_id: typing.Optional[str] = OMIT,
        keep_music: typing.Optional[bool] = OMIT,
        project_name: typing.Optional[str] = OMIT,
        folder_id: typing.Optional[int] = OMIT,
        request_options: typing.Optional[RequestOptions] = None,
    ) -> OrchestratorPipelineCallResult:
        _response = await self._raw_client.create_video(
            prompt=prompt,
            video_url=video_url,
            file_id=file_id,
            keep_music=keep_music,
            project_name=project_name,
            folder_id=folder_id,
            request_options=request_options,
        )
        return _response.data

    async def get_status(
        self, task_id: str, *, request_options: typing.Optional[RequestOptions] = None
    ) -> OrchestratorPipelineResult:
        _response = await self._raw_client.get_status(task_id, request_options=request_options)
        return _response.data

    async def get_result(
        self, run_id: int, *, request_options: typing.Optional[RequestOptions] = None
    ) -> PersonalizeVideoResult:
        _response = await self._raw_client.get_result(run_id, request_options=request_options)
        return _response.data

    async def list_runs(
        self,
        *,
        limit: typing.Optional[int] = None,
        offset: typing.Optional[int] = None,
        request_options: typing.Optional[RequestOptions] = None,
    ) -> PersonalizeVideoRunsOut:
        _response = await self._raw_client.list_runs(
            limit=limit, offset=offset, request_options=request_options
        )
        return _response.data

    async def share_video(
        self, run_id: int, *, request_options: typing.Optional[RequestOptions] = None
    ) -> PersonalizeVideoShareOut:
        _response = await self._raw_client.share_video(run_id, request_options=request_options)
        return _response.data

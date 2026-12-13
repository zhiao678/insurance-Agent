from typing import Annotated

from sqlalchemy.ext.asyncio import AsyncSession
from collections.abc import AsyncIterator

from fastapi import APIRouter, Depends, Header, Request
from fastapi.sse import EventSourceResponse, ServerSentEvent
from app.infra.database import get_session
from .schemas import ChatRequest
from .service import ChatService

router = APIRouter(prefix="/api/v1/chat", tags=["与AI对话接口"])


def get_chat_service(
    request: Request,
    session: AsyncSession = Depends(get_session),
):
    # 1.创建ChatService
    agent = request.app.state.agent
    return ChatService(session, agent)


async def get_validated_chat_service(
    request: ChatRequest,
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatService = Depends(get_chat_service),
) -> ChatService:
    await service.ensure_thread_owned(user_id, request.thread_id)
    return service


@router.post("", response_class=EventSourceResponse)
async def chat(
    request: ChatRequest,
    service: ChatService = Depends(get_validated_chat_service),
) -> AsyncIterator[ServerSentEvent]:
    async for event in service.chat_stream(request):
        yield event

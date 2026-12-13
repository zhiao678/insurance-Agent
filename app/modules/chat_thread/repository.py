from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from uuid import UUID
from .exceptions import ChatThreadNotFoundError
from langchain_core.messages import AIMessage, HumanMessage

from app.modules.chat_thread.schemas import (
    ChatHistoryResponse,
    ChatMessageResponse,
)
from .models import ChatThread


class ChatThreadRepository:

    def __init__(self, session:AsyncSession):
        self.session = session
    #只对对象增
    async def add(self, chat_thread: ChatThread):
        self.session.add(chat_thread)
    #只对对象查
    async def list_by_user(self, user_id: int) -> list[ChatThread]:
        result = await self.session.scalars(
            select(ChatThread)
            .where(ChatThread.user_id == user_id)
            .order_by(
                ChatThread.updated_at.desc(),
                ChatThread.created_at.desc(),
            )
        )
        return list(result.all())

    async def find_owned(
        self,
        thread_id: UUID,#路径参数，直接传入uuid类型的thread_id
        user_id: int,#请求头参数，用Header传入的user_id
    ) -> ChatThread | None:
        return await self.session.scalar(
            select(ChatThread).where(
                ChatThread.id == thread_id,
                ChatThread.user_id == user_id,
            )
        )
    
    async def delete(self, thread: ChatThread):
        await self.session.delete(thread)

    
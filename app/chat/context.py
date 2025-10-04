from pydantic import BaseModel

from app.chat.models import ChatMessage, ChatSession, ChatUser
from app.chat.schemas import ChatMessageSend


class ChatContext(BaseModel):
    session: ChatSession
    user: ChatUser
    src_msg: ChatMessageSend
    should_send: bool = True
    send_msg: ChatMessageSend | None = None
    history: list[ChatMessage] = []

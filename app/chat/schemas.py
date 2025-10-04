# src/chat/models.py
from datetime import UTC, datetime

from beanie import PydanticObjectId
from pydantic import BaseModel, Field

from app.chat.constants import ChatMessageRole, ChatProviderName


class ProviderIdentity(BaseModel):
    """Full provider identity (in ChatUser)."""

    provider_name: ChatProviderName
    external_id: str
    username: str | None = None
    display_name: str | None = None
    linked_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    metadata: dict = {}


class ProviderIdentityEmbedded(BaseModel):
    """
    Minimal provider identity embedded in ChatSession.
    Only for the specific provider of this session.
    """

    provider_name: ChatProviderName
    external_id: str
    username: str | None = None
    display_name: str | None = None


class ChatUserEmbedded(BaseModel):
    """
    User data embedded in ChatSession.
    Includes only the provider identity relevant to this session.
    """

    user_id: PydanticObjectId
    provider_identity: ProviderIdentityEmbedded
    primary_username: str | None = None
    is_active: bool = False
    synced_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class ChatUserCreateCommand(BaseModel):
    """User data for creating a new user."""

    chat_provider_name: ChatProviderName
    external_user_id: str
    primary_username: str | None = None
    is_active: bool = False


class ChatMessageCreateCommand(BaseModel):
    """Chat message presentation isn't stored in the storage provider (does not have an ID)."""

    session_id: PydanticObjectId
    user_ref: PydanticObjectId
    content: str
    role: ChatMessageRole


class ChatSessionCreateCommand(BaseModel):
    """Chat session presentation isn't stored in the storage provider (does not have an ID)."""

    provider: ChatProviderName
    external_chat_id: str
    user_ref: PydanticObjectId
    is_active: bool = False


class ChatMessageSend(BaseModel):
    """Chat message presentation for sending to chat provider API."""

    external_chat_id: str
    content: str
    role: ChatMessageRole


class ChatMessageProviderIdentity(BaseModel):
    provider_name: ChatProviderName
    external_chat_id: str


class ChatMessageValidationResult(BaseModel):
    is_valid: bool
    validation_message: str | None

from datetime import UTC, datetime

from beanie import Document, Link, PydanticObjectId
from pydantic import Field

from app.chat.constants import ChatMessageRole, ChatProviderName
from app.chat.schemas import (
    ChatMessageProviderIdentity,
    ChatMessageSend,
    ChatUserEmbedded,
    ProviderIdentity,
    ProviderIdentityEmbedded,
)


class ChatUser(Document):
    """Full user document - source of truth."""

    provider_identities: list[ProviderIdentity] = []
    provider_lookup: dict = {}  # {"telegram": "123", "discord": "456"}

    primary_username: str | None = None

    is_active: bool = True

    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    class Settings:
        name = "chat_users"
        indexes = [
            [
                ("provider_identities.provider_name", 1),
                ("provider_identities.external_id", 1),
            ],
        ]

    def add_provider_identity(self, identity: ProviderIdentity):
        """Add a provider identity to the user."""
        self.provider_identities.append(identity)
        self.provider_lookup[identity.provider_name] = identity.external_id

    def get_provider_identity(
        self, provider_name: ChatProviderName
    ) -> ProviderIdentity | None:
        """Get identity for specific provider."""
        for identity in self.provider_identities:
            if identity.provider_name == provider_name:
                return identity
        return None

    def to_embedded(self, provider_name: ChatProviderName) -> ChatUserEmbedded:
        """
        Create embedded user data for a specific provider session.
        Only includes the relevant provider identity.
        """
        provider_identity = self.get_provider_identity(provider_name)

        if not provider_identity:
            raise ValueError(f"User has no identity for provider {provider_name}")

        # Create minimal embedded identity
        embedded_identity = ProviderIdentityEmbedded(
            username=provider_identity.username,
            provider_name=provider_identity.provider_name,
            external_id=provider_identity.external_id,
            display_name=provider_identity.display_name,
        )

        return ChatUserEmbedded(
            user_id=self.id,
            provider_identity=embedded_identity,
            primary_username=self.primary_username,
            is_active=self.is_active,
            synced_at=datetime.now(UTC),
        )


class ChatSession(Document):
    """
    Chat session on a specific provider.
    Embeds only the user data relevant to this provider.
    """

    provider: ChatProviderName

    external_chat_id: str

    user: ChatUserEmbedded

    user_ref: Link[ChatUser]

    last_message_at: datetime | None = None
    is_active: bool = False

    # Session metadata
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    class Settings:
        name = "chat_sessions"
        indexes = [
            "session_id",
            "user_ref",
            [("provider", 1), ("external_chat_id", 1)],  # Unique per provider
            [
                ("user.provider_identity.provider_name", 1),
                ("user.provider_identity.external_id", 1),
            ],
            "is_active",
        ]

    async def refresh_user_data(self):
        """Sync embedded user data from source of truth."""
        full_user = await self.user_ref.fetch()

        if full_user:
            # Re-embed with the current provider
            self.user = full_user.to_embedded(self.provider)
            await self.save()


class ChatMessage(Document):
    """Chat message."""

    chat_id: PydanticObjectId

    content: str
    user: ChatUserEmbedded
    role: ChatMessageRole

    provider_identity: ChatMessageProviderIdentity

    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    class Settings:
        name = "chat_messages"
        indexes = [
            "chat_id",
            "user.user_id",
            [
                ("user.provider_identity.provider_name", 1),
                ("user.provider_identity.external_chat_id", 1),
            ],
            [("created_at", -1)],
        ]

    def to_sendable(self) -> ChatMessageSend:
        return ChatMessageSend(
            external_chat_id=self.provider_identity.external_chat_id,
            content=self.content,
            role=self.role,
        )

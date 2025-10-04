from app.chat.models import ChatUser
from app.chat.protocols import ChatUserStorageServiceProtocol
from app.chat.schemas import ChatUserCreateCommand


class MongodbChatUserStorageService(ChatUserStorageServiceProtocol):
    def __init__(self):
        self._document = ChatUser

    async def get_or_store(self, command: ChatUserCreateCommand) -> ChatUser:
        return await self._document.insert_one(command.model_dump())

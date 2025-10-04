from collections.abc import Sequence

from beanie import Document, init_beanie
from loguru import logger

from app.infrastructure.mongodb.config import mongo_settings


async def init_mongo_client(document_models: Sequence[type[Document]]):
    if not document_models:
        raise ValueError("No document models provided")

    # logger.debug("Setting AsyncMongoClient...")

    # client: AsyncMongoClient = AsyncMongoClient(str(mongo_settings.URI))

    logger.debug("Initializing beanie...")

    await init_beanie(
        # database=client.db_name,
        connection_string=str(mongo_settings.URI),
        document_models=document_models,
    )

    logger.debug("Beanie initialized")

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from utils.logger import logger
from vars import Var


class Database:
    def __init__(self):
        self._client = None
        self._db = None

    async def connect(self):
        self._client = AsyncIOMotorClient(
            Var.DATABASE_URL,
            serverSelectionTimeoutMS=30000,
            connectTimeoutMS=30000,
            socketTimeoutMS=30000,
        )
        self._db = self._client["file2link"]
        await self.ensure_indexes()
        logger.info("MongoDB connected")

    async def ensure_indexes(self):
        await self._db.users.create_index("user_id", unique=True)
        await self._db.files.create_index("message_id", unique=True)
        await self._db.banned.create_index("user_id", unique=True)

    async def add_user(self, user_id: int):
        try:
            await self._db.users.update_one(
                {"user_id": user_id},
                {"$setOnInsert": {"user_id": user_id, "is_authorized": False}},
                upsert=True
            )
        except Exception as e:
            logger.error(f"add_user error: {e}")

    async def is_user_exist(self, user_id: int) -> bool:
        user = await self._db.users.find_one({"user_id": user_id})
        return bool(user)

    async def get_all_users(self):
        return self._db.users.find({})

    async def total_users_count(self) -> int:
        return await self._db.users.count_documents({})

    async def delete_user(self, user_id: int):
        await self._db.users.delete_one({"user_id": user_id})

    async def ban_user(self, user_id: int):
        await self._db.banned.update_one(
            {"user_id": user_id},
            {"$set": {"user_id": user_id}},
            upsert=True
        )

    async def unban_user(self, user_id: int):
        await self._db.banned.delete_one({"user_id": user_id})

    async def is_banned(self, user_id: int) -> bool:
        doc = await self._db.banned.find_one({"user_id": user_id})
        return bool(doc)

    async def authorize_user(self, user_id: int):
        await self._db.users.update_one(
            {"user_id": user_id},
            {"$set": {"is_authorized": True}},
            upsert=True
        )

    async def deauthorize_user(self, user_id: int):
        await self._db.users.update_one(
            {"user_id": user_id},
            {"$set": {"is_authorized": False}}
        )

    async def is_authorized(self, user_id: int) -> bool:
        user = await self._db.users.find_one({"user_id": user_id})
        return bool(user and user.get("is_authorized", False))

    async def set_pushinfo(self, info: dict):
        await self._db.settings.update_one(
            {"key": "pushinfo"},
            {"$set": {"key": "pushinfo", "data": info}},
            upsert=True
        )

    async def get_pushinfo(self) -> dict:
        doc = await self._db.settings.find_one({"key": "pushinfo"})
        return doc.get("data", {}) if doc else {}

    async def close(self):
        if self._client:
            self._client.close()


db = Database()

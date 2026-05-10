import asyncio
import asyncpg
from utils.logger import logger
from vars import Var


CREATE_TABLES_SQL = """
CREATE TABLE IF NOT EXISTS users (
    user_id BIGINT PRIMARY KEY,
    is_authorized BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS banned (
    user_id BIGINT PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    data JSONB NOT NULL DEFAULT '{}'
);
"""


class Database:
    def __init__(self):
        self._pool = None

    async def connect(self):
        self._pool = await asyncpg.create_pool(
            Var.DATABASE_URL,
            min_size=2,
            max_size=10,
        )
        async with self._pool.acquire() as conn:
            await conn.execute(CREATE_TABLES_SQL)
        logger.info("PostgreSQL connected")

    async def add_user(self, user_id: int):
        try:
            async with self._pool.acquire() as conn:
                await conn.execute(
                    "INSERT INTO users (user_id) VALUES ($1) ON CONFLICT DO NOTHING",
                    user_id
                )
        except Exception as e:
            logger.error(f"add_user error: {e}")

    async def is_user_exist(self, user_id: int) -> bool:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow("SELECT 1 FROM users WHERE user_id=$1", user_id)
        return bool(row)

    async def get_all_users(self):
        async with self._pool.acquire() as conn:
            rows = await conn.fetch("SELECT user_id FROM users")
        return rows

    async def total_users_count(self) -> int:
        async with self._pool.acquire() as conn:
            val = await conn.fetchval("SELECT COUNT(*) FROM users")
        return val or 0

    async def delete_user(self, user_id: int):
        async with self._pool.acquire() as conn:
            await conn.execute("DELETE FROM users WHERE user_id=$1", user_id)

    async def ban_user(self, user_id: int):
        async with self._pool.acquire() as conn:
            await conn.execute(
                "INSERT INTO banned (user_id) VALUES ($1) ON CONFLICT DO NOTHING",
                user_id
            )

    async def unban_user(self, user_id: int):
        async with self._pool.acquire() as conn:
            await conn.execute("DELETE FROM banned WHERE user_id=$1", user_id)

    async def is_banned(self, user_id: int) -> bool:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow("SELECT 1 FROM banned WHERE user_id=$1", user_id)
        return bool(row)

    async def authorize_user(self, user_id: int):
        async with self._pool.acquire() as conn:
            await conn.execute(
                """INSERT INTO users (user_id, is_authorized) VALUES ($1, TRUE)
                   ON CONFLICT (user_id) DO UPDATE SET is_authorized=TRUE""",
                user_id
            )

    async def deauthorize_user(self, user_id: int):
        async with self._pool.acquire() as conn:
            await conn.execute(
                "UPDATE users SET is_authorized=FALSE WHERE user_id=$1",
                user_id
            )

    async def is_authorized(self, user_id: int) -> bool:
        async with self._pool.acquire() as conn:
            val = await conn.fetchval(
                "SELECT is_authorized FROM users WHERE user_id=$1", user_id
            )
        return bool(val)

    async def set_pushinfo(self, info: dict):
        import json
        json_str = json.dumps(info)
        async with self._pool.acquire() as conn:
            await conn.execute(
                """INSERT INTO settings (key, data)
                   VALUES ('pushinfo', $1::jsonb)
                   ON CONFLICT (key) DO UPDATE SET data = EXCLUDED.data""",
                json_str
            )

    async def get_pushinfo(self) -> dict:
        import json
        async with self._pool.acquire() as conn:
            val = await conn.fetchval(
                "SELECT data FROM settings WHERE key='pushinfo'"
            )
        if val is None:
            return {}
        if isinstance(val, str):
            try:
                return json.loads(val)
            except Exception:
                return {}
        if isinstance(val, dict):
            return val
        return {}

    async def close(self):
        if self._pool:
            await self._pool.close()


db = Database()

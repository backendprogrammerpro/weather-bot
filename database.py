
import asyncpg

async def create_pool():
    return await asyncpg.create_pool(
        user="postgres",
        password="12345",
        database="postgres",
        host="localhost",
        port=5432
    )

async def upsert_user(pool, user_id, language=None, days=None):
    async with pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO users(user_id, language, days)
            VALUES($1, $2, $3)
            ON CONFLICT (user_id) DO UPDATE
            SET language = COALESCE($2, users.language),
                days = COALESCE($3, users.days)
        """, user_id, language, days)

async def get_user(pool, user_id):
    async with pool.acquire() as conn:
        return await conn.fetchrow("SELECT * FROM users WHERE user_id=$1", user_id)

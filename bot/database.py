import aiosqlite
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "bot_data.db")


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript("""
            CREATE TABLE IF NOT EXISTS warnings (
                user_id INTEGER,
                chat_id INTEGER,
                count INTEGER DEFAULT 0,
                PRIMARY KEY (user_id, chat_id)
            );

            CREATE TABLE IF NOT EXISTS settings (
                chat_id INTEGER,
                key TEXT,
                value TEXT,
                PRIMARY KEY (chat_id, key)
            );

            CREATE TABLE IF NOT EXISTS welcome_messages (
                chat_id INTEGER PRIMARY KEY,
                message TEXT
            );

            CREATE TABLE IF NOT EXISTS rules (
                chat_id INTEGER PRIMARY KEY,
                text TEXT
            );

            CREATE TABLE IF NOT EXISTS custom_commands (
                chat_id INTEGER,
                command TEXT,
                response TEXT,
                PRIMARY KEY (chat_id, command)
            );

            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS chats (
                chat_id INTEGER PRIMARY KEY,
                title TEXT,
                joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS recent_messages (
                chat_id INTEGER,
                user_id INTEGER,
                message_hash TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS language (
                chat_id INTEGER PRIMARY KEY,
                lang TEXT DEFAULT 'en'
            );

            CREATE TABLE IF NOT EXISTS log_channels (
                chat_id INTEGER PRIMARY KEY,
                log_channel_id INTEGER
            );

            CREATE TABLE IF NOT EXISTS message_counts (
                chat_id INTEGER,
                user_id INTEGER,
                minute_bucket INTEGER,
                count INTEGER DEFAULT 0,
                PRIMARY KEY (chat_id, user_id, minute_bucket)
            );
        """)
        await db.commit()


async def get_setting(chat_id: int, key: str, default=None):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT value FROM settings WHERE chat_id=? AND key=?",
            (chat_id, key)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else default


async def set_setting(chat_id: int, key: str, value: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO settings (chat_id, key, value) VALUES (?, ?, ?)",
            (chat_id, key, value)
        )
        await db.commit()


async def get_warnings(user_id: int, chat_id: int) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT count FROM warnings WHERE user_id=? AND chat_id=?",
            (user_id, chat_id)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0


async def add_warning(user_id: int, chat_id: int) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO warnings (user_id, chat_id, count) VALUES (?, ?, 1)
               ON CONFLICT(user_id, chat_id) DO UPDATE SET count = count + 1""",
            (user_id, chat_id)
        )
        await db.commit()
        async with db.execute(
            "SELECT count FROM warnings WHERE user_id=? AND chat_id=?",
            (user_id, chat_id)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 1


async def reset_warnings(user_id: int, chat_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "DELETE FROM warnings WHERE user_id=? AND chat_id=?",
            (user_id, chat_id)
        )
        await db.commit()


async def get_welcome(chat_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT message FROM welcome_messages WHERE chat_id=?",
            (chat_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None


async def set_welcome(chat_id: int, message: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO welcome_messages (chat_id, message) VALUES (?, ?)",
            (chat_id, message)
        )
        await db.commit()


async def reset_welcome(chat_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM welcome_messages WHERE chat_id=?", (chat_id,))
        await db.commit()


async def get_rules(chat_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT text FROM rules WHERE chat_id=?", (chat_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None


async def set_rules(chat_id: int, text: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO rules (chat_id, text) VALUES (?, ?)",
            (chat_id, text)
        )
        await db.commit()


async def get_custom_command(chat_id: int, command: str):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT response FROM custom_commands WHERE chat_id=? AND command=?",
            (chat_id, command)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None


async def set_custom_command(chat_id: int, command: str, response: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO custom_commands (chat_id, command, response) VALUES (?, ?, ?)",
            (chat_id, command, response)
        )
        await db.commit()


async def register_user(user_id: int, username: str, first_name: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO users (user_id, username, first_name)
               VALUES (?, ?, ?)
               ON CONFLICT(user_id) DO UPDATE SET
               username=excluded.username,
               first_name=excluded.first_name,
               last_seen=CURRENT_TIMESTAMP""",
            (user_id, username, first_name)
        )
        await db.commit()


async def register_chat(chat_id: int, title: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO chats (chat_id, title) VALUES (?, ?)",
            (chat_id, title)
        )
        await db.commit()


async def get_stats():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT COUNT(*) FROM users") as c:
            users = (await c.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM chats") as c:
            chats = (await c.fetchone())[0]
        return users, chats


async def get_all_chats():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT chat_id FROM chats") as cursor:
            return [row[0] for row in await cursor.fetchall()]


async def get_all_users():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT user_id FROM users") as cursor:
            return [row[0] for row in await cursor.fetchall()]


async def check_duplicate_message(chat_id: int, user_id: int, message_hash: str) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            """SELECT COUNT(*) FROM recent_messages
               WHERE chat_id=? AND user_id=? AND message_hash=?
               AND created_at > datetime('now', '-5 minutes')""",
            (chat_id, user_id, message_hash)
        ) as cursor:
            count = (await cursor.fetchone())[0]
        await db.execute(
            "INSERT INTO recent_messages (chat_id, user_id, message_hash) VALUES (?, ?, ?)",
            (chat_id, user_id, message_hash)
        )
        await db.execute(
            "DELETE FROM recent_messages WHERE created_at < datetime('now', '-10 minutes')"
        )
        await db.commit()
        return count > 0


async def check_message_speed(chat_id: int, user_id: int, limit: int = 5) -> bool:
    import time
    bucket = int(time.time() / 60)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO message_counts (chat_id, user_id, minute_bucket, count)
               VALUES (?, ?, ?, 1)
               ON CONFLICT(chat_id, user_id, minute_bucket)
               DO UPDATE SET count = count + 1""",
            (chat_id, user_id, bucket)
        )
        await db.execute(
            "DELETE FROM message_counts WHERE minute_bucket < ?",
            (bucket - 5,)
        )
        await db.commit()
        async with db.execute(
            "SELECT count FROM message_counts WHERE chat_id=? AND user_id=? AND minute_bucket=?",
            (chat_id, user_id, bucket)
        ) as cursor:
            row = await cursor.fetchone()
            return (row[0] if row else 0) > limit


async def get_log_channel(chat_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT log_channel_id FROM log_channels WHERE chat_id=?", (chat_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None


async def set_log_channel(chat_id: int, log_channel_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO log_channels (chat_id, log_channel_id) VALUES (?, ?)",
            (chat_id, log_channel_id)
        )
        await db.commit()


async def get_language(chat_id: int) -> str:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT lang FROM language WHERE chat_id=?", (chat_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else "en"


async def set_language(chat_id: int, lang: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO language (chat_id, lang) VALUES (?, ?)",
            (chat_id, lang)
        )
        await db.commit()

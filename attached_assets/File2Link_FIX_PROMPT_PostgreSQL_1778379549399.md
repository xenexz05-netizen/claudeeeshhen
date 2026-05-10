# 🔧 FILE2LINK BOT — COMPLETE FIX PROMPT (PostgreSQL)

> Paste this into Replit AI. The bot was built but has bugs preventing it from starting.
> Fix every item below exactly as described. Do not rebuild from scratch — only fix what is listed.

---

## FIX 1 — `requirements.txt` (Missing packages)

Replace the entire `File2Link-Bot/requirements.txt` with this:

```
pyrofork==2.3.48
TgCrypto
asyncpg
aiohttp
uvloop==0.21.0
python-dotenv
psutil
Jinja2
aiofiles
dnspython
```

---

## FIX 2 — `vars.py` (Wrong env variable name + wrong error message)

In `File2Link-Bot/vars.py`, find this line:
```python
DATABASE_URL: str = os.getenv("DATABASE_URL", "")
```
Change it to:
```python
DATABASE_URL: str = os.getenv("DATABASE_URL", os.getenv("POSTGRES_URL", ""))
```

Then find this line:
```python
raise ValueError("Missing required config: DATABASE_URL (PostgreSQL connection string)")
```
Change it to:
```python
raise ValueError(
    "Missing required config: DATABASE_URL\n"
    "Set DATABASE_URL in Replit Secrets to your PostgreSQL connection string.\n"
    "Free PostgreSQL: https://neon.tech  (copy the connection string from there)"
)
```

---

## FIX 3 — `utils/broadcast.py` (Wrong iteration — causes TypeError crash)

In `File2Link-Bot/utils/broadcast.py`, find this line inside `do_broadcast()`:
```python
async for user in await db.get_all_users():
```
Replace it with:
```python
users = await db.get_all_users()
for user in users:
```

Also change `user["user_id"]` to `user[0]` — asyncpg returns Row objects where
the first column is user_id based on the query `SELECT user_id FROM users`.
So the full corrected loop start should be:

```python
users = await db.get_all_users()
for user in users:
    if _cancel_flags.get(broadcast_id):
        break
    user_id = user["user_id"]
```

Actually keep `user["user_id"]` — asyncpg Records support dict-style access by column name.
Just fix the `async for` → regular `for` as shown above.

---

## FIX 4 — `utils/rate_limiter.py` (asyncio.Queue at import time causes warnings)

In `File2Link-Bot/utils/rate_limiter.py`, find the `__init__` method of `RateLimiter`:

```python
def __init__(self):
    self._user_requests: dict = defaultdict(list)
    self._global_requests: list = []
    self._queue: asyncio.Queue = asyncio.Queue(maxsize=Var.MAX_QUEUE_SIZE)
```

Remove the `asyncio.Queue` line. The fixed `__init__` should be:

```python
def __init__(self):
    self._user_requests: dict = defaultdict(list)
    self._global_requests: list = []
```

Also remove `import asyncio` from rate_limiter.py if it is only used for that Queue line.
Check the top imports and remove `import asyncio` only if nothing else in the file uses it.

---

## FIX 5 — `bot/plugins/admin.py` (Add /goforuser and /pushinfo commands)

At the end of `File2Link-Bot/bot/plugins/admin.py`, ADD these two new command handlers.
Do not remove any existing handlers — just append these to the bottom of the file:

```python

# ──────────────────────────────────────────────
# /goforuser — DM Broadcast to all users
# ──────────────────────────────────────────────
@StreamBot.on_message(filters.command("goforuser") & filters.user(Var.OWNER_ID) & filters.private)
async def goforuser_handler(client, message: Message):
    if not message.reply_to_message:
        await message.reply_text(
            "📢 **DM Broadcast**\n\n"
            "Reply to any message (text, photo, video, sticker, document) "
            "with /goforuser to broadcast it to every user in the database via DM.\n\n"
            "**Note:** This sends to ALL users. Use carefully.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("❌ Close", callback_data="close_panel")
            ]])
        )
        return
    await broadcast_message(client, message, mode="all")


# ──────────────────────────────────────────────
# /pushinfo — Stream page announcement banner
# ──────────────────────────────────────────────
@StreamBot.on_message(filters.command("pushinfo") & filters.user(Var.OWNER_ID) & filters.private)
async def pushinfo_handler(client, message: Message):
    if not message.reply_to_message:
        await message.reply_text(
            "📡 **Stream Page Announcement**\n\n"
            "Reply to a **text**, **photo**, or **video** message with /pushinfo.\n"
            "It will appear as a banner at the top of every stream page.\n\n"
            "To **clear** the banner, reply to a message containing only the word: `clear`",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("❌ Close", callback_data="close_panel")
            ]])
        )
        return

    replied = message.reply_to_message
    content_html = ""

    # Handle clear command
    if replied.text and replied.text.strip().lower() == "clear":
        await db.set_pushinfo({"content": None})
        await message.reply_text(
            "✅ **Stream page banner cleared.**\n\nNo announcement will show on the stream page.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("❌ Close", callback_data="close_panel")
            ]])
        )
        return

    # Handle text message
    if replied.text:
        # Sanitize basic HTML characters to prevent injection
        safe_text = replied.text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        content_html = f"<p style='margin:0;'>{safe_text}</p>"

    # Handle photo message
    elif replied.photo:
        import base64
        import os as _os
        try:
            photo_path = await replied.download()
            with open(photo_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode()
            _os.remove(photo_path)
            caption = ""
            if replied.caption:
                safe_cap = replied.caption.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                caption = f"<p style='margin:4px 0 0 0;font-size:14px;'>{safe_cap}</p>"
            content_html = (
                f'<img src="data:image/jpeg;base64,{b64}" '
                f'style="max-width:100%;border-radius:8px;display:block;">'
                f'{caption}'
            )
        except Exception as e:
            await message.reply_text(f"❌ Failed to process photo: {e}")
            return

    # Handle video (show thumbnail text note — don't embed video)
    elif replied.video or replied.animation:
        caption = ""
        if replied.caption:
            safe_cap = replied.caption.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            caption = safe_cap
        content_html = (
            f"<p style='margin:0;'>📹 {caption or 'Video announcement'}</p>"
        )

    # Handle caption-only (forwarded file with caption)
    elif replied.caption:
        safe_cap = replied.caption.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        content_html = f"<p style='margin:0;'>{safe_cap}</p>"

    else:
        await message.reply_text(
            "❌ Unsupported message type.\n\nSend text, photo, or video.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("❌ Close", callback_data="close_panel")
            ]])
        )
        return

    await db.set_pushinfo({"content": content_html})
    await message.reply_text(
        "✅ **Stream page banner updated!**\n\n"
        "The announcement will now appear on all stream page visits.\n"
        "Use /pushinfo (with no reply) to see instructions, "
        "or reply to a message containing `clear` to remove the banner.",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🌐 View Stream Page", url=Var.URL),
            InlineKeyboardButton("❌ Close", callback_data="close_panel"),
        ]])
    )
```

---

## FIX 6 — `utils/messages.py` (Fix MongoDB mention — we use PostgreSQL)

In `File2Link-Bot/utils/messages.py`, find `ABOUT_MSG` and update the database line:

Find:
```python
• MongoDB (permanent storage)
```
Replace with:
```python
• PostgreSQL via asyncpg (permanent storage)
```

---

## FIX 7 — `utils/database.py` (Ensure set_pushinfo stores correctly)

In `File2Link-Bot/utils/database.py`, find the `set_pushinfo` method:

```python
async def set_pushinfo(self, info: dict):
    import json
    async with self._pool.acquire() as conn:
        await conn.execute(
            """INSERT INTO settings (key, data) VALUES ('pushinfo', $1)
               ON CONFLICT (key) DO UPDATE SET data=$1""",
            json.dumps(info)
        )
```

Replace with this corrected version that handles asyncpg JSONB properly:

```python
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
        return json.loads(val)
    if isinstance(val, dict):
        return val
    return {}
```

---

## FIX 8 — `.replit` file (Wrong run command — PORT mismatch)

In the root `.replit` file, find this task:
```toml
[[workflows.workflow.tasks]]
task = "shell.exec"
args = "cd File2Link-Bot && PORT=8000 python main.py"
```

Change it to:
```toml
[[workflows.workflow.tasks]]
task = "shell.exec"
args = "cd File2Link-Bot && python main.py"
```

This removes the PORT=8000 override so the PORT from Replit Secrets (8080) is used correctly.

---

## FIX 9 — Add `/goforuser` and `/pushinfo` to bot commands list

In `File2Link-Bot/main.py`, find the `set_commands()` function:

```python
async def set_commands():
    from pyrogram.types import BotCommand
    user_cmds = [
        BotCommand("start", "Start the bot"),
        BotCommand("help", "How to use the bot"),
        BotCommand("about", "About File2Link Bot"),
    ]
    await StreamBot.set_bot_commands(user_cmds)
```

Replace with:

```python
async def set_commands():
    from pyrogram.types import BotCommand, BotCommandScopeDefault, BotCommandScopeChat
    from pyrogram.types import BotCommandScopeChatMember

    # Commands visible to all users
    user_cmds = [
        BotCommand("start", "Start the bot"),
        BotCommand("help", "How to use the bot"),
        BotCommand("about", "About File2Link Bot"),
    ]
    await StreamBot.set_bot_commands(user_cmds)

    # Additional admin commands (set for owner only in their private chat)
    admin_cmds = user_cmds + [
        BotCommand("goforuser", "Broadcast a message to all users via DM"),
        BotCommand("pushinfo", "Set or clear the stream page announcement banner"),
        BotCommand("broadcast", "Broadcast a message to all users"),
        BotCommand("users", "Show total registered users count"),
        BotCommand("status", "Show bot status and active streams"),
        BotCommand("stats", "Show system CPU, RAM, and disk usage"),
        BotCommand("ban", "Ban a user from using the bot"),
        BotCommand("unban", "Unban a previously banned user"),
        BotCommand("shell", "Run a shell command on the server"),
        BotCommand("restart", "Restart the bot process"),
    ]
    try:
        await StreamBot.set_bot_commands(
            admin_cmds,
            scope=BotCommandScopeChat(chat_id=Var.OWNER_ID)
        )
    except Exception:
        pass  # Ignore if scope setting fails
```

---

## REPLIT SECRETS — REQUIRED (Set these in Replit → Secrets tab)

Make sure ALL of these are set in the Replit **Secrets** tab (not userenv):

| Secret Key | Value | How to get it |
|---|---|---|
| `API_ID` | Your Telegram API ID | my.telegram.org → API Development Tools |
| `API_HASH` | Your Telegram API Hash | Same as above |
| `BOT_TOKEN` | Your bot token | @BotFather on Telegram |
| `OWNER_ID` | Your Telegram user ID | Send any message to @userinfobot |
| `BIN_CHANNEL` | Your log channel ID (starts with -100) | Forward a message inside the channel to @userinfobot |
| `DATABASE_URL` | Your PostgreSQL connection string | See below |
| `FQDN` | Your Replit project URL | The `.replit.dev` URL shown in browser when you run |
| `HAS_SSL` | `True` | |
| `NO_PORT` | `True` | |
| `PORT` | `8080` | |

### How to get a FREE PostgreSQL database (Neon.tech):
1. Go to https://neon.tech and sign up free
2. Create a new project (any name)
3. Click "Connection string" → copy the string that starts with `postgresql://`
4. Paste it as the value for `DATABASE_URL` in Replit Secrets
5. That's it — Neon handles everything, no setup needed

The DATABASE_URL format looks like:
```
postgresql://username:password@ep-something.us-east-2.aws.neon.tech/dbname?sslmode=require
```

---

## VERIFICATION — After Replit AI applies all fixes, do this:

1. Make sure all 9 Secrets above are set in Replit → Secrets tab
2. Click Run
3. Watch the console — you should see these lines in order:
```
✓ PostgreSQL connected
✓ Plugins loaded
✓ Bot started as @filetolink_05bot
✓ Primary client registered
✓ Web server started on port 8080
BOT IS RUNNING ✅
```
4. If you see any error, copy the exact error message and tell Replit AI to fix it
5. Once you see "BOT IS RUNNING", open Telegram and send /start to your bot
6. Forward any file to the bot and test the stream link

---

## SUMMARY OF ALL CHANGES

| Fix | File | What changed |
|---|---|---|
| 1 | requirements.txt | Added asyncpg, dnspython |
| 2 | vars.py | DATABASE_URL reads from POSTGRES_URL as fallback too |
| 3 | utils/broadcast.py | Fixed async for → regular for loop |
| 4 | utils/rate_limiter.py | Removed asyncio.Queue from __init__ |
| 5 | bot/plugins/admin.py | Added /goforuser and /pushinfo handlers |
| 6 | utils/messages.py | Fixed MongoDB mention → PostgreSQL |
| 7 | utils/database.py | Fixed JSONB handling in set_pushinfo/get_pushinfo |
| 8 | .replit | Removed PORT=8000 override from run command |
| 9 | main.py | Added admin commands to set_commands() |

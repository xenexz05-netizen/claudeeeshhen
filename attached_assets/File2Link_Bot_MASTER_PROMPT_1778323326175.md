# 🤖 FILE2LINK BOT — COMPLETE REPLIT AI BUILD PROMPT

> **PASTE THIS ENTIRE DOCUMENT INTO REPLIT AI.**
> This is a self-contained, production-ready build guide. Do not skip any section.

---

## ✅ CODEBASE VERDICT (Based on 8 GitHub Repositories Analysed)

**Winner: Thunder (FileToLink by fyaz05) — `FileToLink-main__1_`**

### Why Thunder Wins Over All 7 Others:

| Criterion | Thunder ✅ | AV-Pro | HydroStreamer | Op-FileLink | KPS | TG-Go | CF-Worker |
|---|---|---|---|---|---|---|---|
| Language | Python | Python | Python | Python | Python | Go | JS |
| Replit-friendly | ✅ Best | ✅ | ✅ | ✅ | ✅ | ❌ Build needed | ❌ CF-only |
| Speed stack | pyrofork+uvloop+TgCrypto | PyroFork | pyrogram | pyrogram | pyrofork+uvloop | goroutines | edge |
| HTTP range requests | ✅ Full | ✅ Full | ✅ | Partial | ✅ Full | ✅ | ✅ |
| Multi-client load balance | ✅ Smart LB | ✅ | Basic | None | ✅ Smart LB | ✅ | N/A |
| Rate limiting + queue | ✅ Priority queue | None | None | None | ✅ Priority queue | None | None |
| Batch processing | ✅ 50 files | ✅ | None | None | ✅ | None | None |
| Admin broadcast | ✅ Full (modes) | ✅ | Basic | Basic | ✅ Full (modes) | None | None |
| Ban system | ✅ User+Channel | ✅ | None | None | ✅ | None | None |
| Token/auth system | ✅ TTL tokens | Premium plugin | None | None | ✅ TTL tokens | None | None |
| Force channel | ✅ | ✅ | ✅ | None | ✅ | None | None |
| FloodWait handling | ✅ Everywhere | Partial | Partial | Partial | ✅ Everywhere | N/A | N/A |
| Code quality | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐ |

**Use Thunder's architecture as your foundation. Incorporate KPS's `motor` (async MongoDB driver) for better async DB performance on Replit.**

---

## 🎯 WHAT YOU ARE BUILDING

A **Telegram file-to-streaming-link bot** called **File2Link Bot** (`@filetolink_05bot`) that:

1. Accepts any file forwarded or sent by users in private chat
2. Copies the file to a private log channel and generates a permanent, secure streaming + download URL
3. Serves the file through a built-in high-speed async HTTP server with full byte-range support
4. Displays a branded glowing green/black themed stream page in the browser
5. Has full admin broadcast capabilities (DM broadcast + stream-page banner)
6. Operates fully via inline keyboard buttons — no plain-text-only replies

---

## 🏗️ TECH STACK — DO NOT DEVIATE

```
Bot Framework   : pyrofork 2.3.x (Pyrogram fork, faster than original)
Encryption      : TgCrypto (C-level MTProto crypto, mandatory for speed)
Event Loop      : uvloop (replaces asyncio loop with libuv, 2-4x faster)
Web Server      : aiohttp (NOT FastAPI — aiohttp is superior for byte streaming)
Database        : motor (async MongoDB driver) + MongoDB Atlas (free tier)
Keep-Alive      : aiohttp self-ping every 14 minutes (Replit free tier)
Python Version  : 3.11 or 3.12
```

### Why This Stack Is Fastest:
- `pyrofork` has better MTProto session handling and stability fixes over vanilla pyrogram
- `TgCrypto` makes Telegram encryption/decryption run in C, not Python — mandatory for any streaming bot
- `uvloop` replaces Python's default asyncio event loop with one backed by libuv (same engine as Node.js)
- `aiohttp` streams responses via `async generators` natively — zero buffering
- HTTP `Range` requests allow browser video players to seek without re-downloading

---

## 📁 COMPLETE PROJECT STRUCTURE

```
File2Link-Bot/
│
├── main.py                          # Entry point — starts bot + web server together
├── config.env                       # All secrets (add to .gitignore)
├── requirements.txt                 # Python dependencies
│
├── bot/
│   ├── __init__.py                  # Initialises StreamBot, multi_clients, work_loads
│   ├── clients.py                   # Multi-client initialisation and load tracking
│   └── plugins/
│       ├── start.py                 # /start, /help, /about — with inline buttons
│       ├── stream.py                # Core: handles forwarded files → generates links
│       ├── admin.py                 # Admin commands: /goforuser, /pushinfo, /broadcast, etc.
│       └── callbacks.py             # Inline button callback handlers
│
├── server/
│   ├── __init__.py                  # aiohttp app setup
│   ├── stream_routes.py             # HTTP routes: /watch/<id>, /<id>, /status
│   └── exceptions.py               # Custom exceptions: FileNotFound, InvalidHash
│
├── utils/
│   ├── bot_utils.py                 # gen_links(), is_admin(), log_newusr(), notify_owner()
│   ├── broadcast.py                 # broadcast_message() with cancel support
│   ├── custom_dl.py                 # ByteStreamer: core async chunk streaming engine
│   ├── database.py                  # MongoDB async database layer (motor)
│   ├── decorators.py                # @check_banned, @require_token, @owner_only
│   ├── file_properties.py           # get_media(), mime type, file size extraction
│   ├── force_channel.py             # Force channel subscription check
│   ├── human_readable.py            # humanbytes() size formatter
│   ├── keepalive.py                 # Self-ping loop for Replit uptime
│   ├── logger.py                    # Logging setup
│   ├── messages.py                  # All bot message templates (never hardcode strings)
│   ├── rate_limiter.py              # Rate limiting with priority queue system
│   ├── render_template.py           # Reads and renders stream.html with file metadata
│   └── time_format.py               # get_readable_time() formatter
│
├── templates/
│   ├── stream.html                  # THE BRANDED STREAM PAGE (full spec below)
│   └── dl.html                      # Auto-redirect download page
│
└── vars.py                          # All config loaded from config.env
```

---

## ⚙️ `config.env` — ALL ENVIRONMENT VARIABLES

```env
# === REQUIRED ===
API_ID=12345678
API_HASH=abcdef1234567890abcdef1234567890
BOT_TOKEN=1234567890:AABBccDDeeFFggHHiiJJkk
OWNER_ID=123456789
BIN_CHANNEL=-1001234567890
DATABASE_URL=mongodb+srv://user:pass@cluster.mongodb.net/
FQDN=your-replit-project-name.replit.app
HAS_SSL=True
NO_PORT=True

# === OPTIONAL — MULTI-CLIENT (add more bot tokens for higher speed) ===
MULTI_TOKEN1=2222222222:AAABBBcccDDDeee
MULTI_TOKEN2=3333333333:FFFGGGhhhIIIjjj

# === OPTIONAL — FEATURES ===
FORCE_CHANNEL_ID=-1009876543210
RATE_LIMIT_ENABLED=False
MAX_FILES_PER_PERIOD=5
RATE_LIMIT_PERIOD_MINUTES=1
MAX_QUEUE_SIZE=100
GLOBAL_RATE_LIMIT=False
MAX_GLOBAL_REQUESTS_PER_MINUTE=60
MAX_BATCH_FILES=50
WORKERS=8
SLEEP_THRESHOLD=600
PING_INTERVAL=840
PORT=8080
```

> **How to get BIN_CHANNEL**: Create a private Telegram channel → add your bot as admin with full rights → forward any message to @userinfobot in that channel to get the ID (starts with -100).
> **DATABASE_URL**: Create a free MongoDB Atlas cluster at mongodb.com → Connect → "Connect your application" → copy the connection string.

---

## 📦 `requirements.txt`

```
pyrofork==2.3.48
TgCrypto
motor
aiohttp
uvloop==0.21.0
python-dotenv
psutil
Jinja2
dnspython
aiofiles
```

---

## 🔷 `vars.py` — CONFIGURATION CLASS

```python
import os
from typing import Optional, Set
from dotenv import load_dotenv
from bot.utils.logger import logger

load_dotenv("config.env")

def _bool(val: str) -> bool:
    return val.strip().lower() in ("true", "1", "yes", "t", "y")

def _int_set(val: str) -> Set[int]:
    result = set()
    for x in val.split():
        try:
            result.add(int(x))
        except ValueError:
            pass
    return result

class Var:
    # Required
    API_ID: int = int(os.getenv("API_ID", "0"))
    API_HASH: str = os.getenv("API_HASH", "")
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    OWNER_ID: int = int(os.getenv("OWNER_ID", "0"))
    BIN_CHANNEL: int = int(os.getenv("BIN_CHANNEL", "0"))
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")

    # Validate required
    _missing = [k for k, v in {"API_ID": API_ID, "API_HASH": API_HASH,
                "BOT_TOKEN": BOT_TOKEN, "OWNER_ID": OWNER_ID,
                "BIN_CHANNEL": BIN_CHANNEL, "DATABASE_URL": DATABASE_URL}.items()
                if not v]
    if _missing:
        raise ValueError(f"Missing required config: {', '.join(_missing)}")

    # Web server
    FQDN: str = os.getenv("FQDN", "localhost")
    HAS_SSL: bool = _bool(os.getenv("HAS_SSL", "True"))
    NO_PORT: bool = _bool(os.getenv("NO_PORT", "True"))
    PORT: int = int(os.getenv("PORT", "8080"))
    PROTOCOL: str = "https" if HAS_SSL else "http"
    PORT_SEGMENT: str = "" if NO_PORT else f":{PORT}"
    URL: str = f"{PROTOCOL}://{FQDN}{PORT_SEGMENT}/"

    # Performance
    WORKERS: int = int(os.getenv("WORKERS", "8"))
    SLEEP_THRESHOLD: int = int(os.getenv("SLEEP_THRESHOLD", "600"))
    PING_INTERVAL: int = int(os.getenv("PING_INTERVAL", "840"))

    # Features
    FORCE_CHANNEL_ID: Optional[int] = int(os.getenv("FORCE_CHANNEL_ID", "0")) or None
    MAX_BATCH_FILES: int = int(os.getenv("MAX_BATCH_FILES", "50"))
    RATE_LIMIT_ENABLED: bool = _bool(os.getenv("RATE_LIMIT_ENABLED", "False"))
    MAX_FILES_PER_PERIOD: int = int(os.getenv("MAX_FILES_PER_PERIOD", "5"))
    RATE_LIMIT_PERIOD_MINUTES: int = int(os.getenv("RATE_LIMIT_PERIOD_MINUTES", "1"))
    MAX_QUEUE_SIZE: int = int(os.getenv("MAX_QUEUE_SIZE", "100"))
    GLOBAL_RATE_LIMIT: bool = _bool(os.getenv("GLOBAL_RATE_LIMIT", "False"))
    MAX_GLOBAL_REQUESTS_PER_MINUTE: int = int(os.getenv("MAX_GLOBAL_REQUESTS_PER_MINUTE", "60"))

    # Multi-client
    MULTI_CLIENT: bool = False  # Set to True at runtime when extra tokens found
    NAME: str = os.getenv("NAME", "File2LinkBot")
```

---

## 🔷 `main.py` — ENTRY POINT

```python
import asyncio
import uvloop
from aiohttp import web
from pyrogram import idle

from bot import StreamBot, multi_clients, work_loads
from bot.clients import initialize_clients, cleanup_clients
from server import web_server
from utils.keepalive import ping_server
from vars import Var

asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())

async def main():
    print("╔══════════════════════════════════════════════════════════╗")
    print("║            FILE2LINK BOT — STARTING UP                  ║")
    print("╚══════════════════════════════════════════════════════════╝")

    await StreamBot.start()
    bot_info = await StreamBot.get_me()
    StreamBot.username = bot_info.username
    print(f"   ✓ Bot started as @{StreamBot.username}")

    await initialize_clients()

    runner = web.AppRunner(await web_server())
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", Var.PORT)
    await site.start()
    print(f"   ✓ Web server started on port {Var.PORT}")
    print(f"   ✓ Public URL: {Var.URL}")

    # Start self-ping keep-alive for Replit
    asyncio.create_task(ping_server())

    print("╔══════════════════════════════════════════════════════════╗")
    print("║                 BOT IS RUNNING ✅                        ║")
    print("╚══════════════════════════════════════════════════════════╝")

    await idle()
    await cleanup_clients()
    await StreamBot.stop()

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🔷 `bot/__init__.py` — BOT INITIALISATION

```python
from pyrogram import Client
from vars import Var

StreamBot = Client(
    name="File2LinkBot",
    api_id=Var.API_ID,
    api_hash=Var.API_HASH,
    bot_token=Var.BOT_TOKEN,
    workers=Var.WORKERS,
    sleep_threshold=Var.SLEEP_THRESHOLD,
    max_concurrent_transmissions=1000,
    in_memory=True
)

# Track all active bot clients (primary + multi-clients)
multi_clients: dict = {}
# Track how many concurrent streams each client is handling
work_loads: dict = {}
```

---

## 🔷 `bot/clients.py` — MULTI-CLIENT SETUP

```python
import asyncio
import os
from pyrogram import Client
from pyrogram.errors import FloodWait
from bot import StreamBot, multi_clients, work_loads
from utils.logger import logger
from vars import Var

async def initialize_clients():
    """Start primary + any extra bot clients for load balancing."""
    multi_clients[0] = StreamBot
    work_loads[0] = 0
    print("   ✓ Primary client registered")

    # Look for MULTI_TOKEN1, MULTI_TOKEN2, ... MULTI_TOKEN20
    extra_tokens = {}
    for i in range(1, 21):
        token = os.getenv(f"MULTI_TOKEN{i}", "").strip()
        if token:
            extra_tokens[i] = token

    if not extra_tokens:
        print("   ℹ No additional tokens — single client mode")
        return

    async def start_client(client_id: int, token: str):
        try:
            client = Client(
                name=f"client_{client_id}",
                api_id=Var.API_ID,
                api_hash=Var.API_HASH,
                bot_token=token,
                workers=Var.WORKERS,
                sleep_threshold=Var.SLEEP_THRESHOLD,
                max_concurrent_transmissions=1000,
                in_memory=True,
                no_updates=True  # Extra clients only serve files, no message handling
            )
            await client.start()
            work_loads[client_id] = 0
            print(f"   ✓ Extra client {client_id} started")
            return client_id, client
        except Exception as e:
            logger.error(f"Failed to start extra client {client_id}: {e}")
            return None

    results = await asyncio.gather(*[
        start_client(i, t) for i, t in extra_tokens.items()
    ])
    for result in results:
        if result:
            cid, client = result
            multi_clients[cid] = client

    if len(multi_clients) > 1:
        Var.MULTI_CLIENT = True
        print(f"   ✓ Multi-client mode: {len(multi_clients)} total clients")

async def cleanup_clients():
    """Gracefully stop all extra clients."""
    for cid, client in multi_clients.items():
        if cid == 0:
            continue
        try:
            await client.stop()
        except Exception as e:
            logger.error(f"Error stopping client {cid}: {e}")
```

---

## 🔷 `utils/custom_dl.py` — CORE STREAMING ENGINE

This is the heart of the bot. Copy Thunder's ByteStreamer implementation exactly:

```python
import asyncio
from typing import Any, AsyncGenerator, Dict
from pyrogram import Client
from pyrogram.errors import FloodWait
from pyrogram.types import Message
from server.exceptions import FileNotFound
from utils.file_properties import get_media
from utils.logger import logger
from vars import Var

class ByteStreamer:
    __slots__ = ('client', 'chat_id')

    def __init__(self, client: Client) -> None:
        self.client = client
        self.chat_id = int(Var.BIN_CHANNEL)

    async def get_message(self, message_id: int) -> Message:
        """Fetch message from BIN_CHANNEL with FloodWait retry."""
        while True:
            try:
                message = await self.client.get_messages(self.chat_id, message_id)
                break
            except FloodWait as e:
                await asyncio.sleep(e.value)
            except Exception as e:
                raise FileNotFound(f"Message {message_id} not found") from e
        if not message or not message.media:
            raise FileNotFound(f"Message {message_id} has no media")
        return message

    async def stream_file(
        self, message_id: int, offset: int = 0, limit: int = 0
    ) -> AsyncGenerator[bytes, None]:
        """Stream file chunks. offset/limit in bytes → converted to 1MB chunk units."""
        message = await self.get_message(message_id)
        chunk_offset = offset // (1024 * 1024)
        chunk_limit = 0
        if limit > 0:
            chunk_limit = ((limit + (1024 * 1024) - 1) // (1024 * 1024)) + 1

        while True:
            try:
                async for chunk in self.client.stream_media(
                    message, offset=chunk_offset, limit=chunk_limit
                ):
                    yield chunk
                break
            except FloodWait as e:
                await asyncio.sleep(e.value)

    async def get_file_info(self, message_id: int) -> Dict[str, Any]:
        """Get file metadata for building HTTP headers."""
        try:
            message = await self.get_message(message_id)
            media = get_media(message)
            if not media:
                return {"message_id": message_id, "error": "No media"}

            media_type = type(media).__name__.lower()
            file_name = getattr(media, 'file_name', None)
            mime_type = getattr(media, 'mime_type', None)

            if not file_name:
                ext_map = {
                    "photo": "jpg", "audio": "mp3", "voice": "ogg",
                    "video": "mp4", "animation": "mp4", "videonote": "mp4",
                    "sticker": "webp"
                }
                ext = ext_map.get(media_type, "bin")
                file_name = f"File2Link_{message_id}.{ext}"

            if not mime_type:
                mime_map = {"photo": "image/jpeg", "voice": "audio/ogg", "videonote": "video/mp4"}
                mime_type = mime_map.get(media_type, "application/octet-stream")

            return {
                "message_id": message_id,
                "file_size": getattr(media, 'file_size', 0) or 0,
                "file_name": file_name,
                "mime_type": mime_type,
                "unique_id": getattr(media, 'file_unique_id', None),
                "media_type": media_type
            }
        except Exception as e:
            return {"message_id": message_id, "error": str(e)}
```

---

## 🔷 `server/stream_routes.py` — HTTP STREAMING SERVER

Implement Thunder's full stream_routes.py with these routes:

- `GET /` → redirect to bot link
- `GET /status` → JSON status (uptime, clients, workload)
- `GET /watch/{hash}{message_id}` → serve `stream.html` (in-browser player)
- `GET /{hash}{message_id}` → serve actual file bytes with Range request support
- `OPTIONS /*` → CORS preflight

**Critical implementation details (copy from Thunder exactly):**
- `CHUNK_SIZE = 1024 * 1024` (1 MB chunks)
- `SECURE_HASH_LENGTH = 6` (first 6 chars of `file_unique_id` as auth hash)
- `MAX_CONCURRENT_PER_CLIENT = 8`
- Full CORS headers on every response
- Smart client selection: find client with lowest `work_loads` value
- Increment `work_loads[client_id]` when stream starts, decrement in `finally` block
- Parse `Range: bytes=X-Y` headers to enable video seek
- Set `Accept-Ranges: bytes`, `Cache-Control: public, max-age=31536000`
- Content-Disposition switches between `inline` (stream) and `attachment` (download) based on query param

---

## 🔷 `utils/bot_utils.py` — LINK GENERATION

```python
from vars import Var

async def gen_links(stored_msg, shortener: bool = False) -> dict:
    """Generate streaming and download URLs from a stored message."""
    from utils.file_properties import get_media, get_fname, get_fsize
    media = get_media(stored_msg)
    unique_id = getattr(media, 'file_unique_id', '')
    secure_hash = unique_id[:6]  # Must match SECURE_HASH_LENGTH in stream_routes
    msg_id = stored_msg.id

    stream_link = f"{Var.URL}watch/{secure_hash}{msg_id}"
    online_link = f"{Var.URL}{secure_hash}{msg_id}"

    return {
        "stream_link": stream_link,
        "online_link": online_link,
        "media_name": get_fname(stored_msg),
        "media_size": get_fsize(stored_msg),
    }
```

---

## 🔷 `bot/plugins/stream.py` — FILE HANDLER

When a user sends/forwards a file in private chat:
1. Call `validate_request_common()` (checks ban, force channel)
2. Show a "Processing…" status message
3. Forward the file to `BIN_CHANNEL` using `message.copy(chat_id=Var.BIN_CHANNEL)`
4. Call `gen_links()` on the copied message
5. Reply with the links message + inline buttons:
   - `🎬 Stream Now` → `stream_link`
   - `⬇️ Download` → `online_link`
6. Delete the "Processing…" status message

**Supported file types**: document, video, photo, audio, voice, animation, video_note, sticker

---

## 🔷 `bot/plugins/admin.py` — ADMIN COMMANDS

### `/goforuser` — DM Broadcast to All Users
```
Admin sends: /goforuser
Then replies to any message (text, photo, video, sticker, document)
Bot forwards/copies that message to every user in the database
Shows live progress: "📢 Broadcast in progress... X/Y sent"
Handles: UserDeactivated, UserIsBlocked, FloodWait, PeerIdInvalid
Removes dead accounts from DB automatically
Shows completion stats: ✅ Sent: X | ❌ Failed: Y | 🗑 Removed: Z | ⏱ Time: T
```

Implementation pattern (from Thunder's broadcast.py):
```python
@StreamBot.on_message(filters.command("goforuser") & filters.user(Var.OWNER_ID) & filters.private)
async def goforuser_handler(client: Client, message: Message):
    if not message.reply_to_message:
        await message.reply_text(
            "📢 **DM Broadcast**\n\nReply to any message with /goforuser to broadcast it to all users.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ Close", callback_data="close_panel")]])
        )
        return
    await broadcast_message(client, message, mode="all")
```

The `broadcast_message()` function (from `utils/broadcast.py`) must:
- Fetch all users via `db.get_all_users()` cursor
- Use `message.reply_to_message.copy(user_id)` to send
- Show a cancellable progress message with a "🛑 Cancel" inline button
- Handle `cancel_{broadcast_id}` callback to stop mid-broadcast
- Retry on `FloodWait` up to 3 times per user
- Run as `asyncio.create_task()` so it doesn't block the bot

### `/pushinfo` — Stream Page Announcement Banner
```
Admin sends: /pushinfo
Then replies to a text, photo, or video message
Bot stores that content in MongoDB as "pushinfo" document
The stream.html page fetches /api/pushinfo on load and displays it
The banner appears in the designated announcement section of stream.html
Supports text formatting, image, or video thumbnail display
```

Implementation:
- Add `/api/pushinfo` GET route to web server that returns JSON `{type, content, media_url}`
- Add `/api/pushinfo` POST route (internal) to update the stored announcement
- The `stream.html` JavaScript fetches `/api/pushinfo` on page load and renders it

### Other Admin Commands (all restricted to `OWNER_ID` in private chat):

| Command | Function |
|---|---|
| `/broadcast` | Alias for `/goforuser` with modes: `all`, `authorized`, `regular` |
| `/users` | Show total user count |
| `/status` | Show bot uptime, active clients, workload distribution |
| `/stats` | Show CPU, RAM, disk, network usage (psutil) |
| `/ban <user_id> [reason]` | Ban a user (negative ID bans a channel) |
| `/unban <user_id>` | Unban a user or channel |
| `/restart` | Restart the bot |
| `/log` | Send the bot.log file |
| `/shell <command>` | Execute shell command (Replit admin tool) |

All commands must reply with **inline buttons**, never plain text only.

---

## 🔷 `bot/plugins/start.py` — USER COMMANDS

### `/start`
Reply with a welcome message and these inline buttons:
```
[ 📖 Help ]  [ ℹ️ About ]
[ 📢 Updates Channel ]
```

### `/help`
Reply with usage instructions and inline buttons:
```
[ ℹ️ About ]  [ 📢 Updates ]
[ ❌ Close ]
```

### Callback handlers (`bot/plugins/callbacks.py`):
- `help_command` → show help text
- `about_command` → show about text
- `close_panel` → delete the message

---

## 🔷 `utils/database.py` — MONGODB (MOTOR ASYNC)

```python
from motor.motor_asyncio import AsyncIOMotorClient
from vars import Var

class Database:
    def __init__(self):
        self._client = AsyncIOMotorClient(Var.DATABASE_URL)
        self.db = self._client["file2link_bot"]
        self.users = self.db.users
        self.banned_users = self.db.banned_users
        self.banned_channels = self.db.banned_channels
        self.pushinfo = self.db.pushinfo          # <-- for /pushinfo command

    async def ensure_indexes(self):
        await self.users.create_index("id", unique=True)
        await self.banned_users.create_index("user_id", unique=True)
        await self.banned_channels.create_index("channel_id", unique=True)

    # Users
    async def add_user(self, user_id: int): ...
    async def is_user_exist(self, user_id: int) -> bool: ...
    async def total_users_count(self) -> int: ...
    async def get_all_users(self): ...
    async def delete_user(self, user_id: int): ...

    # Bans
    async def add_banned_user(self, user_id: int, reason: str, banned_by: int): ...
    async def remove_banned_user(self, user_id: int) -> bool: ...
    async def is_user_banned(self, user_id: int) -> bool: ...
    async def add_banned_channel(self, channel_id: int, reason: str, banned_by: int): ...
    async def remove_banned_channel(self, channel_id: int) -> bool: ...
    async def is_channel_banned(self, channel_id: int) -> bool: ...

    # PushInfo
    async def set_pushinfo(self, content: dict): ...
    async def get_pushinfo(self) -> dict: ...

db = Database()
```

---

## 🔷 `utils/keepalive.py` — REPLIT UPTIME

```python
import asyncio
import aiohttp
from vars import Var
from utils.logger import logger

async def ping_server():
    """Ping the bot's own web server every 14 minutes to prevent Replit sleep."""
    await asyncio.sleep(60)  # Initial delay
    async with aiohttp.ClientSession() as session:
        while True:
            try:
                async with session.get(f"{Var.URL}status") as resp:
                    logger.debug(f"Keep-alive ping: {resp.status}")
            except Exception as e:
                logger.warning(f"Keep-alive ping failed: {e}")
            await asyncio.sleep(840)  # 14 minutes
```

---

## 🎨 `templates/stream.html` — BRANDED STREAM PAGE (FULL SPECIFICATION)

This is the most important visual element. Build it EXACTLY as described:

### Branding Header (top-left corner):
```
"File" → white text
"2Link" → glowing green (#00ff88 with text-shadow glow effect)
" Bot" → white text
```
Full rendered logo: **`File`**`2Link`**` Bot`** (in CSS — white | glow-green | white)

### Colour Palette:
```css
--bg-primary:    #000000   /* Pure black background */
--bg-secondary:  #0a0a0a   /* Card/panel backgrounds */
--bg-card:       #111111   /* Elevated elements */
--green-glow:    #00ff88   /* Primary accent — glowing green */
--green-mid:     #00cc66   /* Secondary green */
--green-dark:    #004422   /* Green border/shadow base */
--text-primary:  #ffffff   /* Main text */
--text-secondary:#b0b0b0   /* Muted text */
--border-color:  rgba(0, 255, 136, 0.2)   /* Subtle green borders */
```

### Glow Effects (CSS):
```css
.glow-green {
    color: #00ff88;
    text-shadow:
        0 0 7px #00ff88,
        0 0 10px #00ff88,
        0 0 21px #00ff88,
        0 0 42px #00cc66;
}
.glow-border {
    border: 1px solid rgba(0, 255, 136, 0.3);
    box-shadow:
        0 0 5px rgba(0, 255, 136, 0.2),
        0 0 20px rgba(0, 255, 136, 0.1),
        inset 0 0 5px rgba(0, 255, 136, 0.05);
}
.glow-btn {
    background: linear-gradient(135deg, #00ff88, #00cc66);
    color: #000;
    font-weight: 700;
    box-shadow:
        0 0 10px rgba(0, 255, 136, 0.5),
        0 0 30px rgba(0, 255, 136, 0.3);
    transition: all 0.3s ease;
}
.glow-btn:hover {
    box-shadow:
        0 0 20px rgba(0, 255, 136, 0.8),
        0 0 50px rgba(0, 255, 136, 0.5);
    transform: translateY(-2px);
}
```

### Page Layout (top to bottom):

```
┌─────────────────────────────────────────────────────────────┐
│  [File2Link Bot logo]                    [Open Bot button]  │
├─────────────────────────────────────────────────────────────┤
│                  📢 PUSHINFO BANNER ZONE                    │
│         (empty by default, filled by /pushinfo command)     │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│                 📄 FILE NAME                                │
│                    TYPE | SIZE                              │
│                                                             │
│  ┌─────────────────── PLAYER/PREVIEW ──────────────────┐   │
│  │  <video> or <audio> or <img> element                │   │
│  │  (auto-detected from mime_type)                     │   │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  [🎬 Stream Now]          [⬇️ Download File]               │
│                                                             │
│  [📋 Copy Stream Link]    [📋 Copy Download Link]          │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                       FOOTER                                │
│   [Open Bot - green button → https://t.me/filetolink_05bot] │
│                                                             │
│            PrimeAutoBots    ← clickable → t.me/PrimeAutoBotz│
│  (Prime=glowing red)(Auto=white)(Bots=glowing blue)         │
│                                                             │
│               takezo_5    ← clickable → t.me/takezo_5       │
│  (tak=white)(ezo_5=glowing green)                           │
└─────────────────────────────────────────────────────────────┘
```

### Footer Username CSS:
```css
/* PrimeAutoBots */
.brand-prime { color: #ff4444; text-shadow: 0 0 7px #ff4444, 0 0 21px #ff4444; }
.brand-auto  { color: #ffffff; }
.brand-bots  { color: #4499ff; text-shadow: 0 0 7px #4499ff, 0 0 21px #4499ff; }

/* takezo_5 */
.tak-white   { color: #ffffff; }
.ezo-green   { color: #00ff88; text-shadow: 0 0 7px #00ff88, 0 0 21px #00ff88; }
```

### Footer HTML:
```html
<footer class="footer">
  <!-- Open Bot Button -->
  <a href="https://t.me/filetolink_05bot" target="_blank" class="open-bot-btn glow-btn">
    🤖 Open Bot
  </a>

  <!-- PrimeAutoBots branding -->
  <div class="footer-brands">
    <a href="https://t.me/PrimeAutoBotz" target="_blank" class="brand-link">
      <span class="brand-prime">Prime</span><span class="brand-auto">Auto</span><span class="brand-bots">Bots</span>
    </a>

    <!-- takezo_5 branding -->
    <a href="https://t.me/takezo_5" target="_blank" class="brand-link">
      <span class="tak-white">tak</span><span class="ezo-green">ezo_5</span>
    </a>
  </div>
</footer>
```

### Player Logic (JavaScript):
```javascript
// Auto-detect media type and render the right player element
const mimeType = "{{ mime_type }}";
const streamUrl = "{{ stream_url }}";
const container = document.getElementById('player-container');

if (mimeType.startsWith('video/')) {
    container.innerHTML = `
        <video controls autoplay preload="metadata" style="width:100%;border-radius:12px;">
            <source src="${streamUrl}" type="${mimeType}">
        </video>`;
} else if (mimeType.startsWith('audio/')) {
    container.innerHTML = `
        <audio controls autoplay preload="metadata" style="width:100%;">
            <source src="${streamUrl}" type="${mimeType}">
        </audio>`;
} else if (mimeType.startsWith('image/')) {
    container.innerHTML = `<img src="${streamUrl}" style="max-width:100%;border-radius:12px;">`;
} else {
    container.innerHTML = `
        <div class="no-preview">
            <span class="glow-green">📄</span>
            <p>Preview not available for this file type.</p>
            <p>Use the download button below.</p>
        </div>`;
}

// Copy to clipboard buttons
function copyLink(url) {
    navigator.clipboard.writeText(url).then(() => {
        showToast('Link copied!');
    });
}

function showToast(msg) {
    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.textContent = msg;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 2500);
}

// PushInfo banner — fetched from /api/pushinfo
fetch('/api/pushinfo')
  .then(r => r.json())
  .then(data => {
    if (data && data.content) {
        document.getElementById('pushinfo-banner').innerHTML = data.content;
        document.getElementById('pushinfo-banner').style.display = 'block';
    }
  }).catch(() => {});
```

### Scan Lines Animation (subtle green CRT effect):
```css
body::after {
    content: '';
    position: fixed;
    top: 0; left: 0;
    width: 100%; height: 100%;
    background: repeating-linear-gradient(
        0deg,
        rgba(0, 255, 136, 0.015) 0px,
        rgba(0, 255, 136, 0.015) 1px,
        transparent 1px,
        transparent 3px
    );
    pointer-events: none;
    z-index: 9999;
}
```

### Mobile Responsive:
```css
@media (max-width: 768px) {
    .action-buttons { flex-direction: column; }
    .action-buttons a { width: 100%; }
    header { padding: 12px 16px; }
}
```

---

## 🔷 `/api/pushinfo` ROUTE

Add these two routes to `server/stream_routes.py`:

```python
@routes.get("/api/pushinfo")
async def get_pushinfo(request: web.Request):
    """Return current pushinfo content as JSON."""
    from utils.database import db
    data = await db.get_pushinfo()
    return web.json_response(data or {"content": None})

@routes.post("/api/pushinfo")  
async def set_pushinfo_api(request: web.Request):
    """Internal endpoint — only callable from bot's /pushinfo command."""
    # Verify request comes from localhost only
    if request.remote not in ("127.0.0.1", "::1"):
        raise web.HTTPForbidden()
    data = await request.json()
    from utils.database import db
    await db.set_pushinfo(data)
    return web.json_response({"status": "ok"})
```

### `/pushinfo` Bot Command Handler:
```python
@StreamBot.on_message(filters.command("pushinfo") & filters.user(Var.OWNER_ID) & filters.private)
async def pushinfo_handler(client: Client, message: Message):
    if not message.reply_to_message:
        await message.reply_text(
            "📡 **Stream Page Announcement**\n\n"
            "Reply to a text, photo, or video message with /pushinfo\n"
            "It will appear as a banner on the stream page.\n\n"
            "To clear the banner, reply to /pushinfo with a message containing just: `clear`",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("❌ Close", callback_data="close_panel")
            ]])
        )
        return

    replied = message.reply_to_message
    content_html = ""

    if replied.text:
        if replied.text.strip().lower() == "clear":
            await db.set_pushinfo({"content": None})
            await message.reply_text("✅ Stream page banner cleared.")
            return
        content_html = f"<p>{replied.text}</p>"
    elif replied.photo:
        # Download photo, serve as base64 in the announcement
        photo_path = await replied.download()
        import base64
        with open(photo_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        content_html = f'<img src="data:image/jpeg;base64,{b64}" style="max-width:100%;border-radius:8px;">'
        os.remove(photo_path)
    elif replied.caption:
        content_html = f"<p>{replied.caption}</p>"

    await db.set_pushinfo({"content": content_html})
    await message.reply_text(
        "✅ **Stream page banner updated!**\n\nThe announcement will appear on all stream page visits.",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🌐 View Stream Page", url=Var.URL),
            InlineKeyboardButton("❌ Close", callback_data="close_panel")
        ]])
    )
```

---

## 🔷 INLINE BUTTON DESIGN SYSTEM

Every bot reply must use inline buttons. Never send plain text without a button option.

### Standard Button Layouts:

**Link response buttons:**
```python
InlineKeyboardMarkup([[
    InlineKeyboardButton("🎬 Stream Now", url=stream_link),
    InlineKeyboardButton("⬇️ Download", url=online_link)
]])
```

**Welcome/start buttons:**
```python
InlineKeyboardMarkup([
    [InlineKeyboardButton("📖 Help", callback_data="help"),
     InlineKeyboardButton("ℹ️ About", callback_data="about")],
    [InlineKeyboardButton("📢 Updates", url="https://t.me/PrimeAutoBotz"),
     InlineKeyboardButton("❌ Close", callback_data="close_panel")]
])
```

**Admin action buttons (always include close):**
```python
InlineKeyboardMarkup([[
    InlineKeyboardButton("🔄 Refresh", callback_data="refresh_stats"),
    InlineKeyboardButton("❌ Close", callback_data="close_panel")
]])
```

**Broadcast status buttons:**
```python
InlineKeyboardMarkup([[
    InlineKeyboardButton("🛑 Cancel Broadcast", callback_data=f"cancel_{broadcast_id}")
]])
```

---

## 🔷 `utils/rate_limiter.py` — RATE LIMITING

Implement Thunder's full `RateLimiter` class with:
- **Priority queues**: authorized users jump ahead of regular users
- **Per-user rate limiting**: configurable requests per time window
- **Global rate limiting**: optional cap on total requests/minute across all users
- **Queue full rejection**: inform user to try again later
- **FloodWait re-queue**: if a queued request hits FloodWait, put it back
- **Auth cache**: cache DB auth lookups for 5 minutes to reduce DB hits
- **Wait time estimation**: tell user "you'll wait approximately X minutes"

---

## 🔷 PERFORMANCE OPTIMISATIONS

Implement all of these:

1. **uvloop**: `asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())` at top of `main.py`

2. **TgCrypto**: Listed in requirements — automatically used by pyrofork. No code needed, just install it.

3. **aiohttp streaming**: Use `web.Response(body=stream_generator(), ...)` where `stream_generator()` is an `async generator`. This streams chunks directly without buffering the full file.

4. **Smart client load balancing**:
```python
def select_optimal_client():
    available = [(cid, load) for cid, load in work_loads.items()
                 if load < MAX_CONCURRENT_PER_CLIENT]
    if available:
        return min(available, key=lambda x: x[1])[0]
    return min(work_loads, key=work_loads.get)  # All busy: pick least loaded
```

5. **Connection keep-alive**: `"Connection": "keep-alive"` header on all file responses

6. **Aggressive caching headers**: `"Cache-Control": "public, max-age=31536000"` so browsers don't re-request the same range

7. **Seek support**: Parse `Range: bytes=X-Y` header. Return `206 Partial Content` with `Content-Range: bytes X-Y/total`. This is what enables video timeline seeking.

8. **HEAD request support**: Return headers without body for all media routes. Browsers send HEAD before GET for video files. Handle it with early return.

9. **CORS headers on every response**:
```python
CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
    "Access-Control-Allow-Headers": "Range, Content-Type, *",
    "Access-Control-Expose-Headers": "Content-Length, Content-Range, Content-Disposition",
}
```

10. **Replit keep-alive**: Ping `/status` every 840 seconds. Also add `PING_INTERVAL` env var so it's configurable.

---

## 🔷 ERROR HANDLING STANDARDS

Every handler must follow this pattern:

```python
try:
    try:
        await some_telegram_call()
    except FloodWait as e:
        await asyncio.sleep(e.value)
        await some_telegram_call()  # Retry once after waiting
except (UserIsBlocked, UserDeactivated, PeerIdInvalid) as e:
    # Handle expected Telegram errors gracefully
    logger.warning(f"Expected error: {e}")
except Exception as e:
    error_id = secrets.token_hex(6)
    logger.error(f"Unexpected error [{error_id}]: {e}", exc_info=True)
    # Notify user with error ID (not internal details)
    await message.reply_text(f"❌ An error occurred. Error ID: `{error_id}`")
```

---

## 🔷 STARTUP SEQUENCE IN `main.py`

```
1. Apply uvloop policy
2. Start StreamBot (pyrofork client)
3. Fetch bot info (username)
4. Initialize multi-clients (if MULTI_TOKEN1 etc exist)
5. Ensure MongoDB indexes (db.ensure_indexes())
6. Set bot commands via set_my_commands()
7. Start aiohttp web server on PORT
8. Create keepalive task
9. Print startup banner with URL and client count
10. Call pyrogram idle() — bot is now live
11. On shutdown: cleanup_clients() → StreamBot.stop()
```

---

## 🔷 BOT COMMANDS (set via Telegram BotFather AND set_my_commands):

**User commands:**
```
start - Start the bot
help - How to use the bot
about - About File2Link Bot
```

**Admin commands (set_my_commands for OWNER_ID only):**
```
goforuser - Broadcast a message to all users
pushinfo - Update stream page announcement
users - Show total user count
status - Bot status and workload
stats - System resource usage
broadcast - Broadcast with mode (all/authorized/regular)
ban - Ban a user or channel
unban - Unban a user or channel
log - Get bot log file
shell - Run a shell command
restart - Restart the bot
```

---

## 🔷 SECURITY REQUIREMENTS

1. **Hash verification**: Every stream/download URL contains the first 6 characters of the file's `file_unique_id`. The server verifies this hash matches before serving. This prevents anyone from guessing message IDs.

2. **BIN_CHANNEL isolation**: Only the bot accesses BIN_CHANNEL. Never expose it publicly.

3. **Owner-only commands**: All admin commands filtered with `filters.user(Var.OWNER_ID)` AND `filters.private` — cannot be triggered from groups.

4. **Input sanitization**: All user IDs parsed as integers. Command arguments validated before use.

5. **Error ID system**: Internal errors log a hex error ID. Users see only the error ID, never stack traces.

6. **Shell command**: `/shell` command is extremely powerful — restrict to OWNER_ID only, always.

---

## 🔷 REPLIT-SPECIFIC SETUP INSTRUCTIONS

After Replit AI builds the code, do this:

1. **In Replit Secrets tab**, add all variables from `config.env` as secrets (do NOT use a `.env` file in production Replit)

2. **In `.replit` file**, set:
```toml
[run]
command = "python main.py"

[languages.python3]
pattern = "**/*.py"

[nix]
channel = "stable-23_05"
```

3. **In `pyproject.toml`** (create if missing):
```toml
[tool.poetry.dependencies]
python = ">=3.11,<3.13"
```

4. **UptimeRobot**: After the bot is running, go to uptimerobot.com → Add Monitor → HTTP(s) → URL: `https://your-repl.replit.app/status` → every 5 minutes. This is backup for the built-in self-ping.

5. **MongoDB Atlas**: 
   - Create free M0 cluster at mongodb.com/atlas
   - Add your Replit's IP to "Network Access" → 0.0.0.0/0 (allow all, since Replit IPs rotate)
   - Create a database user and copy the connection string

6. **Get BIN_CHANNEL ID**:
   - Create a private Telegram channel
   - Add your bot as admin (all permissions)
   - Forward any message to the channel
   - Forward that message to `@userinfobot`
   - The "Forwarded from" ID is your BIN_CHANNEL (starts with -100)

---

## 🔷 FINAL CHECKLIST BEFORE LAUNCH

- [ ] All required env vars set in Replit Secrets
- [ ] Bot added as admin to BIN_CHANNEL
- [ ] MongoDB Atlas cluster created and connection string set
- [ ] FQDN set to `your-project-name.replit.app`
- [ ] HAS_SSL=True, NO_PORT=True
- [ ] Tested file forward → link generation in private chat
- [ ] Stream page loads in Chrome/Safari with correct branding
- [ ] Video seek (timeline drag) works in browser
- [ ] /goforuser command sends test broadcast to self
- [ ] /pushinfo command updates stream page banner
- [ ] /status command returns correct uptime and workload
- [ ] Footer: PrimeAutoBots link → t.me/PrimeAutoBotz ✅
- [ ] Footer: takezo_5 link → t.me/takezo_5 ✅
- [ ] Footer: Open Bot → t.me/filetolink_05bot ✅
- [ ] Colour check: Prime=red-glow, Auto=white, Bots=blue-glow
- [ ] Colour check: tak=white, ezo_5=green-glow
- [ ] Mobile layout looks correct on phone browser

---

## 🔷 COMMON ISSUES & FIXES

| Problem | Fix |
|---|---|
| `CHANNEL_INVALID` error | BIN_CHANNEL ID is wrong. Must start with -100. Verify via @userinfobot |
| Bot not responding | Check OWNER_ID matches your actual Telegram ID (get from @userinfobot) |
| MongoDB connection timeout | Add 0.0.0.0/0 to MongoDB Atlas Network Access |
| Stream page 404 | FQDN doesn't match Replit URL. Check `config.env` FQDN value |
| Video won't play in browser | MIME type issue. Log the mime_type value from file_properties |
| FloodWait loops | Reduce WORKERS, add more MULTI_TOKEN clients |
| Replit sleeps | UptimeRobot + keepalive both needed. Set ping to 5 min in UptimeRobot |
| Module not found | Run `pip install -r requirements.txt` in Replit Shell |

---

*This prompt is based on deep analysis of 8 production Telegram streaming bot codebases. The Thunder architecture (FileToLink by fyaz05) is the definitive winner for Replit deployment due to its combination of pyrofork+uvloop+TgCrypto speed, multi-client load balancing, full HTTP range streaming, comprehensive admin suite, and clean modular code that Replit AI can understand and extend.*

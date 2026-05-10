# 🔧 FILE2LINK BOT — COMPLETE FIX PROMPT (ALL ISSUES)

> The bot was built but has multiple bugs. Fix every single item below exactly as described.
> Do NOT rebuild from scratch. Only modify the specific parts listed.
> Apply all fixes in order from top to bottom.

---

## FIX 1 — `requirements.txt`

Replace the ENTIRE content of `File2Link-Bot/requirements.txt` with this:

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

## FIX 2 — `vars.py`

In `File2Link-Bot/vars.py`, find this line:
```python
DATABASE_URL: str = os.getenv("DATABASE_URL", "")
```
Replace with:
```python
DATABASE_URL: str = os.getenv("DATABASE_URL", os.getenv("POSTGRES_URL", os.getenv("DATABASE_URL", "")))
```

Then find this line:
```python
raise ValueError("Missing required config: DATABASE_URL (PostgreSQL connection string)")
```
Replace with:
```python
raise ValueError(
    "Missing required config: DATABASE_URL\n"
    "Set DATABASE_URL in Replit Secrets to your PostgreSQL connection string.\n"
    "Free PostgreSQL at: https://neon.tech"
)
```

Also add this new variable at the bottom of the Var class (after the NAME line):
```python
BOT_USERNAME: str = os.getenv("BOT_USERNAME", "filetolink_05bot")
```

---

## FIX 3 — `utils/broadcast.py`

In `File2Link-Bot/utils/broadcast.py`, find this line inside `do_broadcast()`:
```python
async for user in await db.get_all_users():
```
Replace with:
```python
users = await db.get_all_users()
for user in users:
```

---

## FIX 4 — `utils/rate_limiter.py`

In `File2Link-Bot/utils/rate_limiter.py`, find the `__init__` method:
```python
def __init__(self):
    self._user_requests: dict = defaultdict(list)
    self._global_requests: list = []
    self._queue: asyncio.Queue = asyncio.Queue(maxsize=Var.MAX_QUEUE_SIZE)
```
Replace with:
```python
def __init__(self):
    self._user_requests: dict = defaultdict(list)
    self._global_requests: list = []
```
Then remove `import asyncio` from the top of rate_limiter.py if asyncio is not used anywhere else in that file.

---

## FIX 5 — `utils/database.py`

In `File2Link-Bot/utils/database.py`, find the entire `set_pushinfo` method and replace it:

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
```

Also find the entire `get_pushinfo` method and replace it:

```python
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
```

---

## FIX 6 — `bot/plugins/admin.py`

At the very bottom of `File2Link-Bot/bot/plugins/admin.py`, ADD these two new handlers.
Do NOT remove or change any existing handlers — only append to the bottom:

```python

# ──────────────────────────────────────────────────────────
# /goforuser — DM Broadcast to all users
# ──────────────────────────────────────────────────────────
@StreamBot.on_message(filters.command("goforuser") & filters.user(Var.OWNER_ID) & filters.private)
async def goforuser_handler(client, message: Message):
    if not message.reply_to_message:
        await message.reply_text(
            "📢 **DM Broadcast**\n\n"
            "Reply to any message (text, photo, video, sticker, document) "
            "with /goforuser to broadcast it to every user via DM.\n\n"
            "⚠️ This sends to ALL users. Use carefully.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("❌ Close", callback_data="close_panel")
            ]])
        )
        return
    await broadcast_message(client, message, mode="all")


# ──────────────────────────────────────────────────────────
# /pushinfo — Update the stream page announcement banner
# ──────────────────────────────────────────────────────────
@StreamBot.on_message(filters.command("pushinfo") & filters.user(Var.OWNER_ID) & filters.private)
async def pushinfo_handler(client, message: Message):
    if not message.reply_to_message:
        await message.reply_text(
            "📡 **Stream Page Announcement**\n\n"
            "Reply to a **text**, **photo**, or **video** message with /pushinfo.\n"
            "It will appear as a banner on the stream page.\n\n"
            "To **clear** the banner, reply to a message containing only: `clear`",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("❌ Close", callback_data="close_panel")
            ]])
        )
        return

    replied = message.reply_to_message
    content_html = ""

    if replied.text and replied.text.strip().lower() == "clear":
        await db.set_pushinfo({"content": None})
        await message.reply_text(
            "✅ **Stream page banner cleared.**",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("❌ Close", callback_data="close_panel")
            ]])
        )
        return

    if replied.text:
        import re
        safe_text = replied.text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        url_pattern = re.compile(r'(https?://[^\s<>"]+|www\.[^\s<>"]+|t\.me/[^\s<>"]+)')
        linked_text = url_pattern.sub(
            lambda m: f'<a href="{m.group(0)}" target="_blank" '
                      f'style="color:#00ff88;text-decoration:underline;">'
                      f'{m.group(0)}</a>',
            safe_text
        )
        content_html = f"<p style='margin:0;line-height:1.6;'>{linked_text}</p>"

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
                caption = f"<p style='margin:8px 0 0 0;font-size:14px;color:#c8d8e4;'>{safe_cap}</p>"
            content_html = (
                f'<img src="data:image/jpeg;base64,{b64}" '
                f'style="max-width:100%;border-radius:8px;display:block;">'
                f'{caption}'
            )
        except Exception as e:
            await message.reply_text(f"❌ Failed to process photo: {e}")
            return

    elif replied.video or replied.animation:
        caption = replied.caption or "Video announcement"
        safe_cap = caption.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        content_html = f"<p style='margin:0;'>📹 {safe_cap}</p>"

    elif replied.caption:
        safe_cap = replied.caption.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        content_html = f"<p style='margin:0;'>{safe_cap}</p>"

    else:
        await message.reply_text(
            "❌ Unsupported message type. Send text, photo, or video.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("❌ Close", callback_data="close_panel")
            ]])
        )
        return

    await db.set_pushinfo({"content": content_html})
    await message.reply_text(
        "✅ **Stream page banner updated!**\n\n"
        "The announcement now appears on all stream page visits.\n"
        "Reply to a message containing `clear` with /pushinfo to remove it.",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🌐 View Stream Page", url=Var.URL),
            InlineKeyboardButton("❌ Close", callback_data="close_panel"),
        ]])
    )
```

---

## FIX 7 — `server/stream_routes.py`

### Part A — Fix root redirect
Find this line:
```python
raise web.HTTPFound(f"https://t.me/{Var.NAME}")
```
Replace with:
```python
raise web.HTTPFound("https://t.me/filetolink_05bot")
```

### Part B — Fix Cloudflare worker.js event scope bug
Find this line in `cloudflare/worker.js`:
```javascript
event.waitUntil(cache.put(cacheKey, response.clone()));
```
Replace with:
```javascript
const cloneForCache = response.clone();
(async () => {
    try { await cache.put(cacheKey, cloneForCache); } catch(e) {}
})();
```

---

## FIX 8 — `utils/messages.py`

In `File2Link-Bot/utils/messages.py`, find this line inside ABOUT_MSG:
```
• MongoDB (permanent storage)
```
Replace with:
```
• PostgreSQL via asyncpg (permanent storage)
```

---

## FIX 9 — `main.py` — Admin bot commands

In `File2Link-Bot/main.py`, find the entire `set_commands()` function:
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

Replace it with:
```python
async def set_commands():
    from pyrogram.types import BotCommand, BotCommandScopeChat

    user_cmds = [
        BotCommand("start", "Start the bot"),
        BotCommand("help", "How to use the bot"),
        BotCommand("about", "About File2Link Bot"),
    ]
    await StreamBot.set_bot_commands(user_cmds)

    admin_cmds = user_cmds + [
        BotCommand("goforuser", "Broadcast a message to all users via DM"),
        BotCommand("pushinfo", "Set or clear the stream page announcement banner"),
        BotCommand("broadcast", "Broadcast a message to all users"),
        BotCommand("users", "Show total registered users"),
        BotCommand("status", "Show bot status and active streams"),
        BotCommand("stats", "Show system CPU RAM and disk usage"),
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
        pass
```

---

## FIX 10 — `templates/stream.html` — Fix header branding

In `File2Link-Bot/templates/stream.html`, find the entire `<header>` block:
```html
<header>
    <div class="logo">
        <span class="prime">Prime</span><span class="auto">Auto</span><span class="bots">Bots</span>
        <span class="sep">|</span>
        <span class="tak">tak</span><span class="ezo">ezo_5</span>
    </div>
    <div class="header-tag">File2Link v2.0</div>
</header>
```

Replace it with:
```html
<header>
    <div class="logo">
        <span style="color:#ffffff;">File</span><span style="color:#00ff88;text-shadow:0 0 10px #00ff88,0 0 25px #00ff88,0 0 45px #00cc66;">2Link</span><span style="color:#ffffff;"> Bot</span>
    </div>
    <a href="https://t.me/filetolink_05bot" target="_blank" class="open-bot-header-btn">
        🤖 Open Bot
    </a>
</header>
```

Also ADD this CSS inside the `<style>` block (anywhere inside it):
```css
.open-bot-header-btn {
    margin-left: auto;
    background: linear-gradient(135deg, #00ff88, #00cc66);
    color: #050a0e;
    font-weight: 700;
    font-size: 0.85rem;
    padding: 8px 18px;
    border-radius: 8px;
    text-decoration: none;
    box-shadow: 0 0 10px rgba(0,255,136,0.5), 0 0 25px rgba(0,255,136,0.2);
    transition: all 0.2s ease;
    white-space: nowrap;
}
.open-bot-header-btn:hover {
    box-shadow: 0 0 20px rgba(0,255,136,0.8), 0 0 45px rgba(0,255,136,0.4);
    transform: translateY(-1px);
}
```

---

## FIX 11 — `templates/stream.html` — Move pushinfo banner to correct position

### Part A — Remove banner from its current position
Find this line (it appears right after the closing `</header>` tag or near the top of body):
```html
<div id="announce-banner"></div>
```
DELETE that line from wherever it currently is.

### Part B — Add banner in correct position
Find the closing `</main>` tag and the opening `<footer>` tag:
```html
    </main>

    <footer>
```

Replace it with:
```html
    </main>

    <div id="announce-banner"></div>

    <footer>
```

### Part C — Update the CSS for the banner
Find the existing `#announce-banner` CSS block:
```css
#announce-banner {
    display: none;
    background: linear-gradient(90deg, #0d1f2d, #0b1a24);
    border-bottom: 1px solid var(--border);
    padding: 10px 24px;
    font-size: 0.85rem;
    color: var(--green);
    position: relative;
    z-index: 9;
}
#announce-banner.visible { display: block; }
```

Replace it with:
```css
#announce-banner {
    display: none;
    max-width: 860px;
    width: calc(100% - 32px);
    margin: 0 auto 24px auto;
    background: rgba(0, 255, 136, 0.06);
    border: 1px solid rgba(0, 255, 136, 0.25);
    border-radius: 12px;
    padding: 16px 20px;
    color: #ffffff;
    font-size: 0.9rem;
    line-height: 1.6;
    position: relative;
    z-index: 5;
    box-shadow: 0 0 20px rgba(0, 255, 136, 0.08);
}
#announce-banner.visible { display: block; }
#announce-banner img {
    max-width: 100%;
    border-radius: 8px;
    display: block;
    margin-bottom: 8px;
}
#announce-banner a {
    color: #00ff88;
    text-decoration: underline;
}
#announce-banner p { margin: 0; }
```

---

## FIX 12 — `templates/stream.html` — Fix pushinfo JavaScript (innerHTML)

In the `<script>` block at the bottom of stream.html, find:
```javascript
banner.textContent = '📌 ' + (data.content || '');
```
Replace with:
```javascript
banner.innerHTML = '📌 &nbsp;' + (data.content || '');
```

---

## FIX 13 — `.replit` — Fix PORT override

In the root `.replit` file, find:
```toml
args = "cd File2Link-Bot && PORT=8000 python main.py"
```
Replace with:
```toml
args = "cd File2Link-Bot && python main.py"
```
If the run command is in a different format (not toml), find wherever `PORT=8000` appears in the run command and remove only `PORT=8000` from it.

---

## REPLIT SECRETS — Set ALL of these in Replit → Secrets tab

| Key | Value | Where to get it |
|---|---|---|
| `API_ID` | Your Telegram API ID (numbers only) | my.telegram.org → API Development Tools |
| `API_HASH` | Your Telegram API Hash | Same page as above |
| `BOT_TOKEN` | Your bot token | @BotFather on Telegram → /mybots |
| `OWNER_ID` | Your personal Telegram user ID | Send any message to @userinfobot |
| `BIN_CHANNEL` | Your log channel ID (starts with -100) | Create private channel → add bot as admin → forward any message inside channel to @userinfobot |
| `DATABASE_URL` | PostgreSQL connection string | neon.tech free tier — copy connection string |
| `FQDN` | Your Replit project public URL | The URL shown in browser when you click Run e.g. `mybot.username.replit.dev` — no https:// prefix |
| `HAS_SSL` | `True` | |
| `NO_PORT` | `True` | |
| `PORT` | `8080` | |
| `BOT_USERNAME` | `filetolink_05bot` | |

### How to get free PostgreSQL from Neon.tech (takes 2 minutes):
1. Go to https://neon.tech and sign up free
2. Click "New Project" — name it anything
3. Once created click "Connection string"
4. Copy the string that starts with `postgresql://`
5. Paste it as the value for `DATABASE_URL` in Replit Secrets
6. Make sure the string ends with `?sslmode=require`
   If it doesn't, add it manually: `postgresql://user:pass@host/db?sslmode=require`

---

## VERIFICATION — After all fixes are applied

Click Run and watch the console. You should see these lines appear in order:
```
╔══════════════════════════════════════════════════════════╗
║            FILE2LINK BOT — STARTING UP                  ║
╚══════════════════════════════════════════════════════════╝
   ✓ PostgreSQL connected
   ✓ Plugins loaded
   ✓ Bot started as @filetolink_05bot
   ✓ Primary client registered
   ✓ Web server started on port 8080
╔══════════════════════════════════════════════════════════╗
║                 BOT IS RUNNING ✅                        ║
╚══════════════════════════════════════════════════════════╝
```

If any error appears instead, copy the exact error text and report it before proceeding.

### Test checklist once BOT IS RUNNING shows:
- [ ] Send /start to bot → should reply with welcome message and inline buttons
- [ ] Forward any video file → should reply with Stream Now + Download buttons
- [ ] Click Stream Now → stream page opens in browser
- [ ] Stream page header shows "File2Link Bot" with 2Link in glowing green
- [ ] Video plays and timeline seeking works (drag the progress bar)
- [ ] Footer shows PrimeAutoBots (Prime=red, Auto=white, Bots=blue) linking to t.me/PrimeAutoBotz
- [ ] Footer shows takezo_5 (tak=white, ezo_5=green) linking to t.me/takezo_5
- [ ] Reply to any text message with /pushinfo → banner appears between video and footer on stream page
- [ ] Reply to /pushinfo with a message containing "clear" → banner disappears
- [ ] Reply to any message with /goforuser → broadcasts to all users
- [ ] /status command returns bot uptime and client info

---

## SUMMARY — All 13 fixes in one view

| Fix | File | What it does |
|---|---|---|
| 1 | requirements.txt | Adds asyncpg so bot can start |
| 2 | vars.py | DATABASE_URL fallback + BOT_USERNAME variable |
| 3 | utils/broadcast.py | Fixes async for → regular for loop crash |
| 4 | utils/rate_limiter.py | Removes asyncio.Queue import-time creation |
| 5 | utils/database.py | Fixes JSONB type mismatch in set_pushinfo |
| 6 | bot/plugins/admin.py | Adds /goforuser and /pushinfo with URL auto-linking |
| 7 | server/stream_routes.py + cloudflare/worker.js | Fixes wrong bot URL + CF worker scope bug |
| 8 | utils/messages.py | Fixes MongoDB mention to PostgreSQL |
| 9 | main.py | Adds admin commands visible only to owner |
| 10 | templates/stream.html | Header now shows File2Link Bot with correct colours |
| 11 | templates/stream.html | Pushinfo banner moved to between player and footer |
| 12 | templates/stream.html | innerHTML fix so photos and links render correctly |
| 13 | .replit | Removes PORT=8000 override from run command |

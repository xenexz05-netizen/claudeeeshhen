import asyncio
import os
import sys

import uvloop
from aiohttp import web
from pyrogram import idle
from pyrogram.errors import FloodWait

from bot import StreamBot, multi_clients, work_loads
from bot.clients import initialize_clients, cleanup_clients
from server import web_server
from utils.database import db
from utils.keepalive import ping_server
from utils.logger import logger
from vars import Var

asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())


def load_plugins():
    import bot.plugins.start
    import bot.plugins.stream
    import bot.plugins.admin
    import bot.plugins.callbacks
    print("   ✓ Plugins loaded (handlers self-registered via @StreamBot decorators)")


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


async def main():
    print("╔══════════════════════════════════════════════════════════╗")
    print("║            FILE2LINK BOT — STARTING UP                  ║")
    print("╚══════════════════════════════════════════════════════════╝")

    await db.connect()
    print("   ✓ PostgreSQL connected")

    load_plugins()

    while True:
        try:
            await StreamBot.start()
            break
        except FloodWait as e:
            print(f"   ⏳ Telegram flood wait: {e.value}s — waiting before retry...")
            logger.warning(f"FloodWait on start: sleeping {e.value}s")
            await asyncio.sleep(e.value + 5)

    bot_info = await StreamBot.get_me()
    StreamBot.username = bot_info.username
    print(f"   ✓ Bot started as @{StreamBot.username}")

    await initialize_clients()
    await set_commands()

    port = Var.PORT
    runner = web.AppRunner(await web_server())
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    print(f"   ✓ Web server started on port {port}")
    print(f"   ✓ Public URL: {Var.URL}")

    asyncio.create_task(ping_server())

    print("╔══════════════════════════════════════════════════════════╗")
    print("║                 BOT IS RUNNING ✅                        ║")
    print("╚══════════════════════════════════════════════════════════╝")

    await idle()

    await cleanup_clients()
    await StreamBot.stop()
    await db.close()
    await runner.cleanup()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user.")

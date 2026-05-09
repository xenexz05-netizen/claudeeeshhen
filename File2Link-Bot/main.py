import asyncio
import os
import sys

import uvloop
from aiohttp import web
from pyrogram import idle

from bot import StreamBot, multi_clients, work_loads
from bot.clients import initialize_clients, cleanup_clients
from server import web_server
from utils.database import db
from utils.keepalive import ping_server
from utils.logger import logger
from vars import Var

import importlib

_PLUGINS = [
    "bot.plugins.start",
    "bot.plugins.stream",
    "bot.plugins.admin",
    "bot.plugins.callbacks",
]


def load_plugins():
    count = 0
    for mod_path in _PLUGINS:
        try:
            mod = importlib.import_module(mod_path)
            for name in dir(mod):
                obj = getattr(mod, name)
                if callable(obj) and hasattr(obj, "handlers"):
                    for handler, group in obj.handlers:
                        StreamBot.add_handler(handler, group)
                        count += 1
        except Exception as e:
            logger.error(f"Failed to load plugin {mod_path}: {e}", exc_info=True)
    return count

asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())


async def set_commands():
    from pyrogram.types import BotCommand
    user_cmds = [
        BotCommand("start", "Start the bot"),
        BotCommand("help", "How to use the bot"),
        BotCommand("about", "About File2Link Bot"),
    ]
    await StreamBot.set_bot_commands(user_cmds)


async def main():
    print("╔══════════════════════════════════════════════════════════╗")
    print("║            FILE2LINK BOT — STARTING UP                  ║")
    print("╚══════════════════════════════════════════════════════════╝")

    await db.connect()
    print("   ✓ PostgreSQL connected")

    await StreamBot.start()
    bot_info = await StreamBot.get_me()
    StreamBot.username = bot_info.username
    print(f"   ✓ Bot started as @{StreamBot.username}")

    handler_count = load_plugins()
    print(f"   ✓ Loaded {handler_count} handlers from {len(_PLUGINS)} plugins")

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

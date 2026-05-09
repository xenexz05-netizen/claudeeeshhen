import asyncio
import os
import platform
import secrets
import subprocess
import time

import psutil
from pyrogram import Client, filters
from pyrogram.errors import FloodWait
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton

from bot import multi_clients, work_loads
from utils.broadcast import broadcast_message
from utils.database import db
from utils.decorators import owner_only
from utils.time_format import get_readable_time
from vars import Var

_start_time = time.time()


@Client.on_message(filters.command("users") & filters.user(Var.OWNER_ID) & filters.private)
async def users_handler(client: Client, message: Message):
    count = await db.total_users_count()
    await message.reply_text(
        f"👥 **Total Users:** `{count}`",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🔄 Refresh", callback_data="refresh_stats"),
            InlineKeyboardButton("❌ Close", callback_data="close_panel"),
        ]])
    )


@Client.on_message(filters.command("status") & filters.user(Var.OWNER_ID) & filters.private)
async def status_handler(client: Client, message: Message):
    uptime = get_readable_time(int(time.time() - _start_time))
    clients_info = "\n".join(
        f"  Client {cid}: {load} active streams"
        for cid, load in work_loads.items()
    )
    total_load = sum(work_loads.values())
    await message.reply_text(
        f"🤖 **Bot Status**\n\n"
        f"⏱ **Uptime:** {uptime}\n"
        f"👥 **Clients:** {len(multi_clients)}\n"
        f"📊 **Total Active Streams:** {total_load}\n\n"
        f"**Workload:**\n{clients_info}",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🔄 Refresh", callback_data="refresh_stats"),
            InlineKeyboardButton("❌ Close", callback_data="close_panel"),
        ]])
    )


@Client.on_message(filters.command("stats") & filters.user(Var.OWNER_ID) & filters.private)
async def stats_handler(client: Client, message: Message):
    cpu = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    uptime = get_readable_time(int(time.time() - _start_time))
    await message.reply_text(
        f"📊 **System Stats**\n\n"
        f"⏱ **Bot Uptime:** {uptime}\n"
        f"🖥 **CPU:** {cpu}%\n"
        f"🧠 **RAM:** {mem.used // 1024**2}MB / {mem.total // 1024**2}MB ({mem.percent}%)\n"
        f"💾 **Disk:** {disk.used // 1024**3}GB / {disk.total // 1024**3}GB ({disk.percent}%)\n"
        f"🐍 **Python:** {platform.python_version()}\n"
        f"🖥 **OS:** {platform.system()} {platform.release()}",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🔄 Refresh", callback_data="refresh_stats"),
            InlineKeyboardButton("❌ Close", callback_data="close_panel"),
        ]])
    )


@Client.on_message(filters.command("goforuser") & filters.user(Var.OWNER_ID) & filters.private)
async def goforuser_handler(client: Client, message: Message):
    if not message.reply_to_message:
        await message.reply_text(
            "📢 **DM Broadcast**\n\nReply to any message with /goforuser to broadcast it to all users.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("❌ Close", callback_data="close_panel")
            ]])
        )
        return
    await broadcast_message(client, message, mode="all")


@Client.on_message(filters.command("broadcast") & filters.user(Var.OWNER_ID) & filters.private)
async def broadcast_handler(client: Client, message: Message):
    if not message.reply_to_message:
        await message.reply_text(
            "📢 **Broadcast**\n\nReply to a message with /broadcast to send it to all users.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("❌ Close", callback_data="close_panel")
            ]])
        )
        return
    await broadcast_message(client, message, mode="all")


@Client.on_message(filters.command("pushinfo") & filters.user(Var.OWNER_ID) & filters.private)
async def pushinfo_handler(client: Client, message: Message):
    if not message.reply_to_message:
        await message.reply_text(
            "📌 **Push Info**\n\nReply to a text/photo/video message with /pushinfo to set the stream page banner.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("❌ Close", callback_data="close_panel")
            ]])
        )
        return

    reply = message.reply_to_message
    info = {}
    if reply.text or reply.caption:
        info = {"type": "text", "content": reply.text or reply.caption}
    elif reply.photo:
        info = {"type": "photo", "content": reply.caption or ""}
    elif reply.video:
        info = {"type": "video", "content": reply.caption or ""}

    await db.set_pushinfo(info)
    await message.reply_text(
        "✅ **Stream page announcement updated!**",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("❌ Close", callback_data="close_panel")
        ]])
    )


@Client.on_message(filters.command("ban") & filters.user(Var.OWNER_ID) & filters.private)
async def ban_handler(client: Client, message: Message):
    args = message.text.split()
    if len(args) < 2:
        await message.reply_text("Usage: /ban <user_id>")
        return
    try:
        user_id = int(args[1])
        await db.ban_user(user_id)
        await message.reply_text(f"✅ User `{user_id}` has been banned.")
    except ValueError:
        await message.reply_text("❌ Invalid user ID.")


@Client.on_message(filters.command("unban") & filters.user(Var.OWNER_ID) & filters.private)
async def unban_handler(client: Client, message: Message):
    args = message.text.split()
    if len(args) < 2:
        await message.reply_text("Usage: /unban <user_id>")
        return
    try:
        user_id = int(args[1])
        await db.unban_user(user_id)
        await message.reply_text(f"✅ User `{user_id}` has been unbanned.")
    except ValueError:
        await message.reply_text("❌ Invalid user ID.")


@Client.on_message(filters.command("log") & filters.user(Var.OWNER_ID) & filters.private)
async def log_handler(client: Client, message: Message):
    try:
        await message.reply_document("bot.log", caption="📋 Bot Log File")
    except Exception as e:
        await message.reply_text(f"❌ Could not send log: {e}")


@Client.on_message(filters.command("shell") & filters.user(Var.OWNER_ID) & filters.private)
async def shell_handler(client: Client, message: Message):
    cmd = message.text.split(None, 1)
    if len(cmd) < 2:
        await message.reply_text("Usage: /shell <command>")
        return
    try:
        result = subprocess.run(
            cmd[1], shell=True, capture_output=True, text=True, timeout=30
        )
        output = result.stdout or result.stderr or "No output"
        if len(output) > 4000:
            output = output[:4000] + "\n... (truncated)"
        await message.reply_text(f"```\n{output}\n```")
    except subprocess.TimeoutExpired:
        await message.reply_text("❌ Command timed out (30s limit)")
    except Exception as e:
        await message.reply_text(f"❌ Error: {e}")


@Client.on_message(filters.command("restart") & filters.user(Var.OWNER_ID) & filters.private)
async def restart_handler(client: Client, message: Message):
    await message.reply_text("🔄 Restarting bot...")
    os.execv(__import__("sys").executable, [__import__("sys").executable] + __import__("sys").argv)

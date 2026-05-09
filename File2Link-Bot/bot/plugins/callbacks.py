from pyrogram import Client
from pyrogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from utils.broadcast import cancel_broadcast
from utils.database import db
from utils.messages import START_MSG, HELP_MSG, ABOUT_MSG
from utils.force_channel import check_force_sub
from vars import Var


@Client.on_callback_query()
async def callback_handler(client: Client, query: CallbackQuery):
    data = query.data

    if data == "close_panel":
        try:
            await query.message.delete()
        except Exception:
            await query.answer("Closed.")
        return

    if data == "home":
        await query.message.edit_text(
            START_MSG,
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("📖 Help", callback_data="help"),
                    InlineKeyboardButton("ℹ️ About", callback_data="about"),
                ],
                [
                    InlineKeyboardButton("📢 Updates", url="https://t.me/PrimeAutoBotz"),
                    InlineKeyboardButton("❌ Close", callback_data="close_panel"),
                ],
            ]),
            disable_web_page_preview=True,
        )
        await query.answer()
        return

    if data == "help":
        await query.message.edit_text(
            HELP_MSG.format(max_batch=Var.MAX_BATCH_FILES),
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("🏠 Home", callback_data="home"),
                    InlineKeyboardButton("❌ Close", callback_data="close_panel"),
                ]
            ]),
        )
        await query.answer()
        return

    if data == "about":
        await query.message.edit_text(
            ABOUT_MSG,
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("🏠 Home", callback_data="home"),
                    InlineKeyboardButton("❌ Close", callback_data="close_panel"),
                ]
            ]),
            disable_web_page_preview=False,
        )
        await query.answer()
        return

    if data == "refresh_stats":
        count = await db.total_users_count()
        await query.answer(f"Total users: {count}", show_alert=False)
        return

    if data == "check_sub":
        if await check_force_sub(client, query.message):
            await query.message.edit_text("✅ Subscription verified! You can now use the bot.")
        else:
            await query.answer("❌ Please join the channel first!", show_alert=True)
        return

    if data.startswith("cancel_"):
        broadcast_id = data[len("cancel_"):]
        if cancel_broadcast(broadcast_id):
            await query.answer("🛑 Broadcast cancellation requested.", show_alert=True)
        else:
            await query.answer("Broadcast already finished.", show_alert=True)
        return

    await query.answer("Unknown action.", show_alert=False)

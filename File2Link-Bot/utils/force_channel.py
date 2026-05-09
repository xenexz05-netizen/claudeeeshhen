from pyrogram import Client
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors import UserNotParticipant
from vars import Var


async def check_force_sub(client: Client, message: Message) -> bool:
    if not Var.FORCE_CHANNEL_ID:
        return True
    try:
        member = await client.get_chat_member(Var.FORCE_CHANNEL_ID, message.from_user.id)
        if member.status.value in ("left", "banned", "kicked"):
            raise UserNotParticipant
        return True
    except UserNotParticipant:
        try:
            invite = await client.export_chat_invite_link(Var.FORCE_CHANNEL_ID)
        except Exception:
            invite = "https://t.me/"
        await message.reply_text(
            "**You must join our channel first!**\n\nPlease join and try again.",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("📢 Join Channel", url=invite)],
                [InlineKeyboardButton("✅ I've Joined", callback_data="check_sub")]
            ])
        )
        return False
    except Exception:
        return True

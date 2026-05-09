from pyrogram import Client
from vars import Var

StreamBot = Client(
    name="sessions/File2LinkBot",
    api_id=Var.API_ID,
    api_hash=Var.API_HASH,
    bot_token=Var.BOT_TOKEN,
    workers=Var.WORKERS,
    sleep_threshold=Var.SLEEP_THRESHOLD,
    max_concurrent_transmissions=1000,
)

multi_clients: dict = {}
work_loads: dict = {}

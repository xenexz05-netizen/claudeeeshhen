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
    in_memory=True,
    plugins=dict(root="bot/plugins")
)

multi_clients: dict = {}
work_loads: dict = {}

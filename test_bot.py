
import os
import asyncio

from dotenv import load_dotenv
from telegram import Bot

load_dotenv()

async def main():
    token = os.getenv("BOT_TOKEN")

    async with Bot(token) as bot:
        me = await bot.get_me()

        print("Connected bot:", me.username)

        updates = await bot.get_updates(timeout=10)

        print("Updates received:", len(updates))

        for update in updates:
            print("Update ID:", update.update_id)

asyncio.run(main())

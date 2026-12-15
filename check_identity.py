import asyncio
from telegram import Bot
from config import BOT_TOKEN

async def main():
    async with Bot(BOT_TOKEN) as bot:
        me = await bot.get_me()
        print("Connected username:", me.username)

asyncio.run(main())
import asyncio
from aiogram import Bot, Dispatcher, executor
from aiogram.contrib.fsm_storage.memory import MemoryStorage

from coreF.config import BOT_TOKEN

storage = MemoryStorage()
loop = asyncio.get_event_loop()
bot = Bot(BOT_TOKEN, parse_mode='HTML', disable_web_page_preview=True)
dp = Dispatcher(bot, storage=storage, loop=loop)

if __name__ == '__main__':    # Run this file to start the bot 
    from handlersF.base import dp, on_startup
    executor.start_polling(dp, on_startup=on_startup)

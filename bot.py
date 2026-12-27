import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from config import settings
from database.db import init_db
from handlers import start, promise, settings as settings_handler
from services.reminder import start_reminder_scheduler

logging.basicConfig(level=logging.INFO, stream=sys.stdout)

async def main():
    await init_db()
    
    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher()

    dp.include_router(start.router)
    dp.include_router(promise.router)
    dp.include_router(settings_handler.router)

    start_reminder_scheduler(bot)

    logging.info("Starting 'কথার খাতা' (Promise Keeper) Bot...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot stopped.")
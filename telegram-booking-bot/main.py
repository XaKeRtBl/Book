import asyncio

from aiogram import Bot, Dispatcher

from config import get_settings
from db import init_db
from handlers.admin import register_admin_handlers
from handlers.booking import router as booking_router
from scheduler import setup_scheduler


async def main() -> None:
    settings = get_settings()
    bot = Bot(settings.bot_token)
    dp = Dispatcher()

    await init_db()

    dp.include_router(booking_router)
    dp.include_router(register_admin_handlers(settings))

    scheduler = setup_scheduler(bot)

    try:
        print("✅ Bot is running")
        await dp.start_polling(bot)
    finally:
        scheduler.shutdown(wait=False)
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())

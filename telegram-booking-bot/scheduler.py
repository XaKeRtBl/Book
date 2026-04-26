from datetime import datetime

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from db import get_reminder_candidates, mark_reminder_sent


def _hours_left(target: datetime) -> float:
    return (target - datetime.now()).total_seconds() / 3600


async def check_reminders(bot: Bot) -> None:
    for row in await get_reminder_candidates():
        booking_id, user_id, full_name, services, booking_date, booking_time, sent_24, sent_2 = row
        target_dt = datetime.fromisoformat(f"{booking_date}T{booking_time}")
        left = _hours_left(target_dt)

        if 23 <= left <= 24 and not sent_24:
            await bot.send_message(
                user_id,
                f"⏰ Напоминание: завтра запись на {services} в {booking_time} ({booking_date}).",
            )
            await mark_reminder_sent(booking_id, "24")

        if 1 <= left <= 2 and not sent_2:
            await bot.send_message(
                user_id,
                f"⏰ Напоминание: через ~2 часа запись на {services} в {booking_time}.",
            )
            await mark_reminder_sent(booking_id, "2")


def setup_scheduler(bot: Bot) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler()
    scheduler.add_job(check_reminders, "interval", minutes=10, args=[bot])
    scheduler.start()
    return scheduler

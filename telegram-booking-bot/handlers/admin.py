from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from config import Settings
from db import delete_booking, list_upcoming

router = Router()


def register_admin_handlers(settings: Settings) -> Router:
    @router.message(Command("list"))
    async def admin_list(message: Message) -> None:
        if message.from_user.id not in settings.admin_ids:
            await message.answer("Команда только для администратора.")
            return

        rows = await list_upcoming(30)
        if not rows:
            await message.answer("Пока нет записей.")
            return

        lines = ["Ближайшие записи:"]
        for row in rows:
            booking_id, full_name, services, booking_date, booking_time, phone = row
            lines.append(
                f"#{booking_id} | {booking_date} {booking_time} | {full_name} | {services} | {phone}"
            )

        await message.answer("\n".join(lines))

    @router.message(Command("cancel"))
    async def admin_cancel(message: Message) -> None:
        if message.from_user.id not in settings.admin_ids:
            await message.answer("Команда только для администратора.")
            return

        parts = (message.text or "").split()
        if len(parts) != 2 or not parts[1].isdigit():
            await message.answer("Используй формат: /cancel <id>. Пример: /cancel 14")
            return

        deleted = await delete_booking(int(parts[1]))
        if deleted:
            await message.answer("✅ Запись удалена.")
        else:
            await message.answer("Запись с таким ID не найдена.")

    return router

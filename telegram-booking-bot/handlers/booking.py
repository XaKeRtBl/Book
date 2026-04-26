from datetime import datetime

from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from db import create_booking, get_booked_times
from keyboards.booking import cancel_keyboard, dates_keyboard, services_keyboard, slots_keyboard
from services.booking_data import TIME_SLOTS, next_days

router = Router()


class BookingStates(StatesGroup):
    selecting_services = State()
    selecting_date = State()
    selecting_time = State()
    waiting_phone = State()


@router.message(CommandStart())
async def start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(BookingStates.selecting_services)
    await state.update_data(services=[])

    await message.answer(
        "Привет! Выбери одну или несколько услуг и нажми «Готово».",
        reply_markup=services_keyboard(set()),
    )


@router.callback_query(BookingStates.selecting_services, F.data.startswith("srv:"))
async def process_services(callback: CallbackQuery, state: FSMContext) -> None:
    action = callback.data.split(":", 1)[1]
    data = await state.get_data()
    selected = set(data.get("services", []))

    if action == "done":
        if not selected:
            await callback.answer("Выбери хотя бы одну услугу", show_alert=True)
            return

        await state.update_data(services=sorted(selected))
        await state.set_state(BookingStates.selecting_date)
        await callback.message.edit_text(
            "Выбери дату:",
            reply_markup=dates_keyboard(next_days(10)),
        )
        await callback.answer()
        return

    if action in selected:
        selected.remove(action)
    else:
        selected.add(action)

    await state.update_data(services=sorted(selected))
    await callback.message.edit_reply_markup(reply_markup=services_keyboard(selected))
    await callback.answer()


@router.callback_query(BookingStates.selecting_date, F.data.startswith("date:"))
async def process_date(callback: CallbackQuery, state: FSMContext) -> None:
    booking_date = callback.data.split(":", 1)[1]
    booked_times = await get_booked_times(booking_date)
    free_slots = [slot for slot in TIME_SLOTS if slot not in booked_times]

    if not free_slots:
        await callback.answer("На эту дату мест нет", show_alert=True)
        return

    await state.update_data(booking_date=booking_date)
    await state.set_state(BookingStates.selecting_time)
    await callback.message.edit_text(
        f"Дата: {booking_date}\nТеперь выбери время:",
        reply_markup=slots_keyboard(free_slots),
    )
    await callback.answer()


@router.callback_query(BookingStates.selecting_time, F.data.startswith("slot:"))
async def process_slot(callback: CallbackQuery, state: FSMContext) -> None:
    slot = callback.data.split(":", 1)[1]
    await state.update_data(booking_time=slot)
    await state.set_state(BookingStates.waiting_phone)

    await callback.message.edit_text(
        "Отправь номер телефона для подтверждения записи (например: +79991234567).",
        reply_markup=cancel_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "cancel")
async def cancel_booking(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text("Запись отменена. Нажми /start, чтобы начать заново.")
    await callback.answer()


@router.message(BookingStates.waiting_phone)
async def process_phone(message: Message, state: FSMContext) -> None:
    phone = (message.text or "").strip()
    if not phone.startswith("+") or len(phone) < 8:
        await message.answer("Похоже на неверный номер. Пример: +79991234567")
        return

    data = await state.get_data()
    services = ", ".join(data["services"])
    booking_date = data["booking_date"]
    booking_time = data["booking_time"]

    booking_dt = datetime.fromisoformat(f"{booking_date}T{booking_time}")
    if booking_dt <= datetime.now():
        await message.answer("Это время уже в прошлом. Нажми /start и выбери другой слот.")
        await state.clear()
        return

    booking_id = await create_booking(
        user_id=message.from_user.id,
        username=message.from_user.username,
        full_name=message.from_user.full_name,
        services=services,
        booking_date=booking_date,
        booking_time=booking_time,
        phone=phone,
    )

    await message.answer(
        "✅ Запись создана!\n"
        f"Номер: #{booking_id}\n"
        f"Услуги: {services}\n"
        f"Дата: {booking_date}\n"
        f"Время: {booking_time}\n"
        f"Телефон: {phone}"
    )
    await state.clear()

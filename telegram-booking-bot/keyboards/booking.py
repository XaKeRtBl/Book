from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from services.booking_data import SERVICES


def services_keyboard(selected: set[str]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for service in SERVICES:
        mark = "✅" if service in selected else "▫️"
        builder.button(text=f"{mark} {service}", callback_data=f"srv:{service}")

    builder.adjust(1)
    builder.button(text="Готово", callback_data="srv:done")
    return builder.as_markup()


def dates_keyboard(dates: list[str]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for date_str in dates:
        builder.button(text=date_str, callback_data=f"date:{date_str}")
    builder.adjust(2)
    return builder.as_markup()


def slots_keyboard(slots: list[str]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for slot in slots:
        builder.button(text=slot, callback_data=f"slot:{slot}")
    builder.adjust(3)
    return builder.as_markup()


def cancel_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Отмена", callback_data="cancel")]]
    )

# Telegram Booking Bot (Portfolio)

Готовый Telegram-бот для записи клиентов: выбор нескольких услуг, выбор даты, свободных слотов и напоминания.

## Возможности
- выбор **нескольких** услуг через inline-кнопки;
- календарь на 10 ближайших дней;
- показ только свободных временных слотов;
- сохранение заявок в SQLite (`bookings.db`);
- напоминания за ~24 часа и ~2 часа;
- админ-команды:
  - `/list` — список ближайших записей;
  - `/cancel <id>` — удалить запись.

## Быстрый старт
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Заполни `.env`:
- `BOT_TOKEN` — токен от @BotFather;
- `ADMIN_IDS` — ID администратора (можно несколько через запятую);
- `TIMEZONE` — временная зона (например `Europe/Moscow`).

Запуск:
```bash
python main.py
```

## Структура
- `main.py` — запуск бота;
- `config.py` — настройки из окружения;
- `db.py` — работа с SQLite;
- `handlers/booking.py` — сценарий записи;
- `handlers/admin.py` — админ-команды;
- `scheduler.py` — фоновые напоминания;
- `keyboards/booking.py` — inline-клавиатуры.

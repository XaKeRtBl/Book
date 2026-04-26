from datetime import datetime, timedelta

SERVICES = [
    "Стрижка",
    "Маникюр",
    "Окрашивание",
]

TIME_SLOTS = [
    "10:00",
    "11:00",
    "12:00",
    "13:00",
    "14:00",
    "15:00",
    "16:00",
    "17:00",
    "18:00",
]


def next_days(days: int = 10) -> list[str]:
    today = datetime.now().date()
    return [(today + timedelta(days=offset)).isoformat() for offset in range(days)]

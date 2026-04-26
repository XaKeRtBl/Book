import aiosqlite

DB_PATH = "bookings.db"


CREATE_TABLE_QUERY = """
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    username TEXT,
    full_name TEXT,
    services TEXT NOT NULL,
    booking_date TEXT NOT NULL,
    booking_time TEXT NOT NULL,
    phone TEXT NOT NULL,
    reminder_24_sent INTEGER NOT NULL DEFAULT 0,
    reminder_2_sent INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


async def init_db() -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(CREATE_TABLE_QUERY)
        await db.commit()


async def get_booked_times(booking_date: str) -> set[str]:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT booking_time FROM bookings WHERE booking_date = ?",
            (booking_date,),
        )
        rows = await cursor.fetchall()
    return {row[0] for row in rows}


async def create_booking(
    user_id: int,
    username: str | None,
    full_name: str,
    services: str,
    booking_date: str,
    booking_time: str,
    phone: str,
) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            INSERT INTO bookings (user_id, username, full_name, services, booking_date, booking_time, phone)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, username, full_name, services, booking_date, booking_time, phone),
        )
        await db.commit()
        return cursor.lastrowid


async def list_upcoming(limit: int = 20) -> list[tuple]:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            SELECT id, full_name, services, booking_date, booking_time, phone
            FROM bookings
            ORDER BY booking_date ASC, booking_time ASC
            LIMIT ?
            """,
            (limit,),
        )
        return await cursor.fetchall()


async def delete_booking(booking_id: int) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("DELETE FROM bookings WHERE id = ?", (booking_id,))
        await db.commit()
        return cursor.rowcount


async def get_reminder_candidates() -> list[tuple]:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            SELECT id, user_id, full_name, services, booking_date, booking_time,
                   reminder_24_sent, reminder_2_sent
            FROM bookings
            """
        )
        return await cursor.fetchall()


async def mark_reminder_sent(booking_id: int, reminder_kind: str) -> None:
    field = "reminder_24_sent" if reminder_kind == "24" else "reminder_2_sent"
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(f"UPDATE bookings SET {field} = 1 WHERE id = ?", (booking_id,))
        await db.commit()

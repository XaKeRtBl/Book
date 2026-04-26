from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    bot_token: str
    admin_ids: set[int]
    timezone: str = "Europe/Moscow"



def get_settings() -> Settings:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("BOT_TOKEN is not set in .env")

    raw_admins = os.getenv("ADMIN_IDS", "")
    admin_ids = {
        int(item.strip()) for item in raw_admins.split(",") if item.strip().isdigit()
    }

    return Settings(
        bot_token=token,
        admin_ids=admin_ids,
        timezone=os.getenv("TIMEZONE", "Europe/Moscow"),
    )

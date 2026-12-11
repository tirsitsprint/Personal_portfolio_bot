import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is missing")

if not ADMIN_ID or not ADMIN_ID.isdigit():
    raise ValueError("ADMIN_ID must be numeric")

ADMIN_ID = int(ADMIN_ID)
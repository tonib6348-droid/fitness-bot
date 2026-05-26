import os

BOT_TOKEN = os.getenv("BOT_TOKEN")
OMNIROUTE_API_KEY = os.getenv("OMNIROUTE_API_KEY")
LIGHTRAG_API_KEY = os.getenv("LIGHTRAG_API_KEY")
ALLOWED_USER_IDS = [int(uid.strip()) for uid in os.getenv("ALLOWED_USER_IDS", "").split(",") if uid.strip()]

OMNIROUTE_URL = "http://localhost:20128/api/v1/chat/completions"
LIGHTRAG_URL = "http://localhost:9621"

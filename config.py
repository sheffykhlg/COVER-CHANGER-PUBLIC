# ────────────────────────
# ❖ ᴄᴏᴠᴇʀ ᴄʜᴀɴɢᴇʀ ʙᴏᴛ ❖
# ✦ ᴄʀᴇᴅɪᴛ: @DESIBOTZ
# ✦ ᴅᴇᴠᴇʟᴏᴘᴇʀ: @sheffysamra1bot
# ➜ ᴘʟᴇᴀsᴇ ᴅᴏ ɴᴏᴛ ᴄʜᴀɴɢᴇ ᴄʀᴇᴅɪᴛ
# ────────────────────────

import os

API_ID = int(os.environ.get("API_ID", 0))
API_HASH = os.environ.get("API_HASH", "")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
SESSION_STRING = os.environ.get("SESSION_STRING", None)
MONGO_URI = os.environ.get("MONGO_URI", "")
ADMIN_ID = int(os.environ.get("ADMIN_ID", 0))
LOG_CHANNEL = int(os.environ["LOG_CHANNEL"]) if os.environ.get("LOG_CHANNEL") not in (None, "", "0") else None
SUPPORT_CHAT = os.environ.get("SUPPORT_CHAT", "")
START_IMG = os.environ.get("START_IMG", "bot_dp.jpg")

FSUB_ENV = os.environ.get("FSUB_ID", "")
if FSUB_ENV:
    try:
        FSUB_ID = [int(x.strip()) for x in FSUB_ENV.split(",") if x.strip()]
    except Exception:
        FSUB_ID = []
else:
    FSUB_ID = []

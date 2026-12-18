# ────────────────────────
# ❖ ᴄᴏᴠᴇʀ ᴄʜᴀɴɢᴇʀ ʙᴏᴛ ❖
# ✦ ᴄʀᴇᴅɪᴛ: @DESIBOTZ
# ✦ ᴅᴇᴠᴇʟᴏᴘᴇʀ: @sheffysamra1bot
# ➜ ᴘʟᴇᴀsᴇ ᴅᴏ ɴᴏᴛ ᴄʜᴀɴɢᴇ ᴄʀᴇᴅɪᴛ
# ────────────────────────

import os
from pyrogram import Client, filters, enums
from motor.motor_asyncio import AsyncIOMotorClient
from config import MONGO_URI, ADMIN_ID

_mongo_client = None
_db = None

def get_connector_db():
    global _mongo_client, _db
    if _mongo_client is None:
        _mongo_client = AsyncIOMotorClient(MONGO_URI)
        _db = _mongo_client["cover_bot_db"]["channel_map"]
    return _db

@Client.on_message(filters.command("setch") & filters.user(ADMIN_ID) & filters.private)
async def set_channel_map(client, message):
    try:
        target_id = int(message.text.split(None, 1)[1].strip())
        
        if not str(target_id).startswith("-100"):
            await message.reply_text("<b> ᴇʀʀᴏʀ:</b> ᴄʜᴀɴɴᴇʟ ɪᴅ ᴍᴜsᴛ sᴛᴀʀᴛ ᴡɪᴛʜ <code>-100</code>.")
            return

        current_db = get_connector_db()
        await current_db.update_one(
            {"admin_id": message.from_user.id},
            {"$set": {"target_id": target_id}},
            upsert=True
        )
        await message.reply_text(
            f"<b> ᴄʜᴀɴɴᴇʟ ᴄᴏɴɴᴇᴄᴛᴇᴅ!</b>\n\n"
            f"<b>ᴛᴀʀɢᴇᴛ:</b> <code>{target_id}</code>\n\n"
            f"<i>ʙᴏᴛ ᴍᴜsᴛ ʙᴇ ᴀᴅᴍɪɴ ɪɴ ᴛʜᴀᴛ ᴄʜᴀɴɴᴇʟ.</i>"
        )
    except:
        await message.reply_text(
            "<b> ᴜsᴀɢᴇ:</b>\n"
            "<code>/setch -100xxxxx</code>"
        )

@Client.on_message(filters.command("viewch") & filters.user(ADMIN_ID) & filters.private)
async def view_channels(client, message):
    current_db = get_connector_db()
    doc = await current_db.find_one({"admin_id": message.from_user.id})
    if doc:
        await message.reply_text(
            f"<b> ᴄᴏɴɴᴇᴄᴛᴇᴅ ᴄʜᴀɴɴᴇʟ:</b>\n\n"
            f"• <code>{doc['target_id']}</code>"
        )
    else:
        await message.reply_text("<b> ɴᴏ ᴄʜᴀɴɴᴇʟ ᴄᴏɴɴᴇᴄᴛᴇᴅ.</b>")

@Client.on_message(filters.command("delch") & filters.user(ADMIN_ID) & filters.private)
async def delete_channel(client, message):
    current_db = get_connector_db()
    result = await current_db.delete_one({"admin_id": message.from_user.id})
    if result.deleted_count:
        await message.reply_text("<b> ᴄʜᴀɴɴᴇʟ ᴅɪsᴄᴏɴɴᴇᴄᴛᴇᴅ.</b>")
    else:
        await message.reply_text("<b> ɴᴏ ᴄʜᴀɴɴᴇʟ ᴡᴀs ᴄᴏɴɴᴇᴄᴛᴇᴅ.</b>")

async def get_target_channel(user_id):
    current_db = get_connector_db()
    doc = await current_db.find_one({"admin_id": user_id})
    if doc:
        return doc.get("target_id")
    return None


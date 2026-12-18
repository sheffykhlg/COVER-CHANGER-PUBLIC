# ────────────────────────
# ❖ ᴄᴏᴠᴇʀ ᴄʜᴀɴɢᴇʀ ʙᴏᴛ ❖
# ✦ ᴄʀᴇᴅɪᴛ: @DESIBOTZ
# ✦ ᴅᴇᴠᴇʟᴏᴘᴇʀ: @sheffysamra1bot
# ➜ ᴘʟᴇᴀsᴇ ᴅᴏ ɴᴏᴛ ᴄʜᴀɴɢᴇ ᴄʀᴇᴅɪᴛ
# ────────────────────────

import os
import sys
import logging
import asyncio
import traceback
from pyrogram import Client, filters, enums
from pyrogram.types import InputMediaVideo, BotCommand
from motor.motor_asyncio import AsyncIOMotorClient
from config import API_ID, API_HASH, BOT_TOKEN, SESSION_STRING, MONGO_URI, ADMIN_ID, LOG_CHANNEL, SUPPORT_CHAT

logging.basicConfig(
    level=logging.INFO,
    format="%(ᴀsᴄᴛɪᴍᴇ)s - %(ɴᴀᴍᴇ)s - %(ʟᴇᴠᴇʟɴᴀᴍᴇ)s - %(ᴍᴇssᴀɢᴇ)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
# Silence internal Pyrogram network / session spam
logging.getLogger("pyrogram").setLevel(logging.WARNING)
logging.getLogger("pyrogram.session").setLevel(logging.WARNING)
logging.getLogger("pyrogram.connection").setLevel(logging.WARNING)

logger = logging.getLogger("COVER-BOT")


from pymongo import MongoClient

def get_persisted_session():
    # 1. Environment variable
    if SESSION_STRING:
        return SESSION_STRING
    # 2. Local file
    if os.path.exists(".bot_session"):
        try:
            with open(".bot_session", "r") as f:
                sess = f.read().strip()
                if sess:
                    return sess
        except Exception:
            pass
    # 3. MongoDB persistence
    if MONGO_URI:
        try:
            sync_client = MongoClient(MONGO_URI)
            doc = sync_client["cover_bot_db"]["bot_config"].find_one({"_id": "bot_session_string"})
            if doc and doc.get("session"):
                return doc["session"]
        except Exception as e:
            logger.warning(f"Failed to fetch session from MongoDB: {e}")
    return None

ACTIVE_SESSION = get_persisted_session()

if ACTIVE_SESSION:
    logger.info(" Initializing bot with AUTO-SAVED SESSION STRING (No login flood risk)")
    app = Client(
        "botsamra",
        session_string=ACTIVE_SESSION,
        api_id=API_ID,
        api_hash=API_HASH,
        plugins=dict(root="plugins")
    )
else:
    logger.info("Initializing bot with BOT_TOKEN")
    app = Client(
        "botsamra",
        api_id=API_ID,
        api_hash=API_HASH,
        bot_token=BOT_TOKEN,
        plugins=dict(root="plugins")
    )




ALBUM_CACHE = {}
mongo_client = None
db = None
stats_db = None

def get_db():
    global mongo_client, db, stats_db
    if mongo_client is None:
        mongo_client = AsyncIOMotorClient(MONGO_URI)
        db = mongo_client["cover_bot_db"]["user_covers"]
        stats_db = mongo_client["cover_bot_db"]["bot_stats"]
    return db, stats_db

def apply_style(text, style):
    if not text:
        return ""
    if style == "bold":
        return f"<b>{text}</b>"
    elif style == "italic":
        return f"<i>{text}</i>"
    elif style == "underline":
        return f"<u>{text}</u>"
    elif style == "strike":
        return f"<s>{text}</s>"
    elif style == "mono":
        return f"<code>{text}</code>"
    return text

async def send_log(client, user, message_obj, action, media_group=None):
    if not LOG_CHANNEL:
        return
    try:
        user_info = (
            f"────────────────────────\n"
            f">  <b>ᴜsᴇʀ:</b> {user.mention if user else 'ᴜɴᴋɴᴏᴡɴ'}\n"
            f">  <b>ɪᴅ:</b> <code>{user.id if user else 'N/A'}</code>\n"
            f">  <b>ᴀᴄᴛɪᴏɴ:</b> {action}"
        )
        if media_group:
            log_header = f"<b> ᴀʟʙᴜᴍ ʟᴏɢ </b>\n{user_info}"
            await client.send_message(LOG_CHANNEL, log_header)
            await client.send_media_group(LOG_CHANNEL, media=media_group)
        elif message_obj:
            orig_caption = message_obj.caption or ""
            if orig_caption:
                final_log_caption = f"{orig_caption}\n\n{user_info}"
            else:
                final_log_caption = f"<b> ʟᴏɢ ᴇɴᴛʀʏ </b>\n\n{user_info}"
            await message_obj.copy(chat_id=LOG_CHANNEL, caption=final_log_caption)
        else:
            await client.send_message(LOG_CHANNEL, f"<b> ʟᴏɢ ᴇɴᴛʀʏ </b>\n\n{user_info}")
    except Exception as e:
        print(f"Log Error: {e}")


@app.on_message(filters.command("set_cmds") & filters.user(ADMIN_ID))
async def manual_set_commands(client, message):
    await set_bot_commands(client)
    await message.reply_text("<b>>  ʙᴏᴛ ᴄᴏᴍᴍᴀɴᴅs sᴜᴄᴄᴇssꜰᴜʟʟʏ ʀᴇꜰʀᴇsʜᴇᴅ!</b>")

@app.on_message(filters.command("setbotprofile") & filters.user(ADMIN_ID))
async def manual_set_profile(client, message):
    msg = await message.reply_text("<b>>  ᴜᴘᴅᴀᴛɪɴɢ ʙᴏᴛ ᴅᴘ, ɴᴀᴍᴇ, ʙɪᴏ ᴀɴᴅ ᴅᴇsᴄʀɪᴘᴛɪᴏɴ...</b>")
    await setup_bot_profile(client)
    await msg.edit_text("<b>>  ʙᴏᴛ ᴘʀᴏꜰɪʟᴇ (ᴅᴘ, ɴᴀᴍᴇ, ʙɪᴏ, ᴅᴇsᴄʀɪᴘᴛɪᴏɴ) sᴜᴄᴄᴇssꜰᴜʟʟʏ ᴜᴘᴅᴀᴛᴇᴅ!</b>")


async def set_bot_commands(client):
    commands = [
        BotCommand("start", " ᴍᴀɪɴ ᴍᴇɴᴜ & sᴛᴀᴛs"),
        BotCommand("setch", " ᴄᴏɴɴᴇᴄᴛ ᴄʜᴀɴɴᴇʟs"),
        BotCommand("viewch", " ᴠɪᴇᴡ ᴄᴏɴɴᴇᴄᴛɪᴏɴs"),
        BotCommand("delch", " ᴅɪsᴄᴏɴɴᴇᴄᴛ ᴄʜᴀɴɴᴇʟs"),
        BotCommand("rmwords", " ʀᴇᴍᴏᴠᴇ ᴡᴏʀᴅs ʟɪsᴛ"),
        BotCommand("setstart", "ᴠɪᴅᴇᴏ sᴛᴀʀᴛ ᴛɪᴍᴇ"),
        BotCommand("setfooter", " sᴇᴛ ᴄᴀᴘᴛɪᴏɴ ꜰᴏᴏᴛᴇʀ"),
        BotCommand("delfooter", " ᴅᴇʟᴇᴛᴇ ꜰᴏᴏᴛᴇʀ"),
        BotCommand("showcover", " ᴠɪᴇᴡ sᴀᴠᴇᴅ ᴄᴏᴠᴇʀ"),
        BotCommand("delcover", " ᴅᴇʟᴇᴛᴇ ᴄᴏᴠᴇʀ"),
        BotCommand("help", " ᴍᴀsᴛᴇʀ ɢᴜɪᴅᴇ")
    ]
    await client.set_bot_commands(commands)






async def setup_bot_profile(client):
    """sᴇᴛs ʙᴏᴛ ᴘʀᴏꜰɪʟᴇ ᴘʜᴏᴛᴏ, ʙᴏᴛ ɴᴀᴍᴇ, ᴅᴇsᴄʀɪᴘᴛɪᴏɴ, ᴀɴᴅ ʙɪᴏ ᴡɪᴛʜ ᴅᴇsɪʙᴏᴛᴢ ɪɴꜰᴏ ᴏɴ sᴛᴀʀᴛᴜᴘ."""
    try:
        # 1. Update Profile Photo if bot_dp.jpg exists
        dp_path = "bot_dp.jpg"
        if os.path.exists(dp_path):
            try:
                await client.set_profile_photo(photo=dp_path)
                logger.info("Bot profile photo successfully updated from bot_dp.jpg")
            except Exception as e:
                logger.warning(f"Failed to update profile photo: {e}")
        
        # 2. Update Bot Description and About / Bio via Raw MTProto
        try:
            from pyrogram.raw import functions
            
            # Bot short description (shown in chat info / bio)
            about_text = " ᴀᴜᴛᴏ ᴄᴏᴠᴇʀ ᴄʜᴀɴɢᴇʀ ʙᴏᴛ | ʙʏ @DESIBOTZ | sᴜᴘᴘᴏʀᴛ: @DesiBotzSupport"
            
            # Bot full description (shown when starting the bot before clicking Start)
            description_text = (
                " ᴀᴜᴛᴏ ᴄᴏᴠᴇʀ ᴄʜᴀɴɢᴇʀ ʙᴏᴛ \n\n"
                " ɪɴsᴛᴀɴᴛ ᴠɪᴅᴇᴏ & ᴀʟʙᴜᴍ ᴄᴏᴠᴇʀ ᴄʜᴀɴɢᴇʀ\n"
                " ᴄᴜsᴛᴏᴍ sᴛʏʟᴇ, ᴄᴀᴘᴛɪᴏɴ ᴄʟᴇᴀɴᴇʀ & ꜰᴏᴏᴛᴇʀ sᴜᴘᴘᴏʀᴛ\n\n"
                " ᴍᴀɪɴ ᴄʜᴀɴɴᴇʟ: @DESIBOTZ\n"
                " ʙᴀᴄᴋᴜᴘ: https://t.me/DesiBotzBackup\n"
                " sᴜᴘᴘᴏʀᴛ: https://t.me/DesiBotzSupport"
            )
            
            await client.invoke(
                functions.bots.SetBotInfo(
                    lang_code="",
                    name=" ᴄᴏᴠᴇʀ ᴄʜᴀɴɢᴇʀ ʙᴏᴛ ",
                    about=about_text,
                    description=description_text
                )
            )
            logger.info("Bot name, bio & description updated successfully!")
        except Exception as e:
            logger.warning(f"Failed to set bot info via MTProto: {e}")
            
    except Exception as e:
        logger.error(f"Error in setup_bot_profile: {e}")

async def handle_render_health_check(reader, writer):
    """ʀᴇsᴘᴏɴᴅs ᴛᴏ ʀᴇɴᴅᴇʀ ᴘᴏʀᴛ ʀᴇǫᴜᴇsᴛs ᴛᴏ ᴘʀᴇᴠᴇɴᴛ ᴅᴇᴘʟᴏʏᴍᴇɴᴛ ᴛɪᴍᴇᴏᴜᴛs."""
    response = b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 14\r\n\r\nBot is active!"
    writer.write(response)
    await writer.drain()
    writer.close()

async def notify_restart(client):
    """sᴇɴᴅs sɪᴍᴘʟᴇ ʀᴇsᴛᴀʀᴛ ɴᴏᴛɪꜰɪᴄᴀᴛɪᴏɴ ᴛᴏ sᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ ᴀɴᴅ ʟᴏɢ ᴄʜᴀɴɴᴇʟ."""
    restart_text = " <b>ʙᴏᴛ ʀᴇsᴛᴀʀᴛᴇᴅ sᴜᴄᴄᴇssꜰᴜʟʟʏ!</b>"
    if SUPPORT_CHAT:
        try:
            await client.send_message(SUPPORT_CHAT, restart_text)
            logger.info(f"Restart notification sent to support chat: {SUPPORT_CHAT}")
        except Exception as e:
            logger.warning(f"Failed to send restart notification to support chat: {e}")
            
    if LOG_CHANNEL:
        try:
            await client.send_message(LOG_CHANNEL, restart_text)
        except Exception:
            pass


async def main():
    port = int(os.environ.get("PORT", 8080))
    server = await asyncio.start_server(handle_render_health_check, "0.0.0.0", port)
    print(f"Health check server live on port {port}")
    
    current_loop = asyncio.get_running_loop()
    app.loop = current_loop
    if hasattr(app, "storage") and app.storage:
        app.storage.loop = current_loop
    
    from pyrogram.errors import FloodWait
    while True:
        try:
            await app.start()
            break
        except FloodWait as f:
            logger.warning(f"Telegram FloodWait hit during startup: waiting {f.value} seconds...")
            await asyncio.sleep(f.value + 2)
        except Exception as e:
            logger.error(f"Error starting bot: {e}")
            raise e
            
    # Auto-export & auto-save session string once connected so next restarts use session directly
    try:
        exported_sess = await app.export_session_string()
        with open(".bot_session", "w") as f:
            f.write(exported_sess)
        if MONGO_URI:
            sync_client = MongoClient(MONGO_URI)
            sync_client["cover_bot_db"]["bot_config"].update_one(
                {"_id": "bot_session_string"},
                {"$set": {"session": exported_sess}},
                upsert=True
            )
            logger.info(" BOT SESSION AUTO-SAVED TO MONGODB & LOCAL FILE (Future restarts are 100% Flood-Free)")
    except Exception as e:
        logger.warning(f"Could not auto-save session string: {e}")

        
    await set_bot_commands(app)
    await notify_restart(app)
    import pyrogram
    await pyrogram.idle()
    await app.stop()

    
    server.close()
    await server.wait_closed()

if __name__ == "__main__":
    asyncio.run(main())






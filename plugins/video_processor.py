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
from pyrogram.types import InputMediaVideo
from motor.motor_asyncio import AsyncIOMotorClient
from config import MONGO_URI, LOG_CHANNEL

logger = logging.getLogger("COVER-PROCESSOR")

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

async def get_cover_data(current_db, chat_id, user_id):
    # Cover: chat record first (channels/groups), then user record.
    # /setstart is saved on the user record, so merge it in when the
    # cover came from a channel/group record that has no start_time.
    data = await current_db.find_one({"user_id": chat_id})
    if not data or "cover_id" not in data:
        data = await current_db.find_one({"user_id": user_id})
    if data and "cover_id" in data and chat_id != user_id and not data.get("start_time"):
        user_data = await current_db.find_one({"user_id": user_id})
        if user_data and user_data.get("start_time"):
            data = {**data, "start_time": user_data["start_time"]}
    return data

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
        logger.error(f"Log Error: {e}")


@Client.on_message((filters.video | filters.document) & (filters.private | filters.channel | filters.group))
async def video_handler(client, message):
    sender_id = message.from_user.id if message.from_user else message.chat.id
    logger.info(f"Incoming media message from {sender_id} in chat {message.chat.id} (video={bool(message.video)}, doc={bool(message.document)})")
    if message.document:
        if not (message.document.mime_type and message.document.mime_type.startswith("video/")):
            return
    if message.media_group_id:
        group_id = message.media_group_id
        if group_id not in ALBUM_CACHE:
            ALBUM_CACHE[group_id] = []
            asyncio.create_task(process_album(client, group_id, message.chat.id))
        ALBUM_CACHE[group_id].append(message)
        return
    await process_single_video(client, message)

async def process_single_video(client, message):
    chat_id = message.chat.id
    user_id = message.from_user.id if message.from_user else chat_id
    logger.info(f"Processing single video for user {user_id} in chat {chat_id}")
    current_db, current_stats_db = get_db()
    
    data = await get_cover_data(current_db, chat_id, user_id)

    if not data or "cover_id" not in data:
        logger.warning(f"No cover found in DB for chat {chat_id} / user {user_id}")
        if message.chat.type == enums.ChatType.PRIVATE:
            await message.reply_text("<b>>  ɴᴏ ᴄᴏᴠᴇʀ ꜰᴏᴜɴᴅ. ᴘʟᴇᴀsᴇ sᴇɴᴅ ᴀ ᴘʜᴏᴛᴏ ꜰɪʀsᴛ.</b>")
        return

    logger.info(f"Cover found: {data['cover_id']}, processing video...")
    status_msg = None
    if message.chat.type == enums.ChatType.PRIVATE:
        status_msg = await message.reply_text("<b>>  ᴘʀᴏᴄᴇssɪɴɢ ʏᴏᴜʀ ᴠɪᴅᴇᴏ... </b>")
        
    cover_path = None
    
    try:
        from plugins.connector import get_target_channel
        target_channel = await get_target_channel(user_id) if message.chat.type == enums.ChatType.PRIVATE else None
        send_to = target_channel if target_channel else chat_id
        logger.info(f"Target destination: {send_to}")
        
        logger.info(f"Downloading cover image...")
        cover_path = await client.download_media(data["cover_id"])
        
        original_caption = message.caption or ""
        rm_words_list = data.get("rm_words", [])
        
        if rm_words_list:
            for word in rm_words_list:
                original_caption = original_caption.replace(word, "")
            while "  " in original_caption:
                original_caption = original_caption.replace("  ", " ")
        
        user_style = data.get("style", "normal")
        final_caption = apply_style(original_caption.strip(), user_style)
        
        user_footer = data.get("footer", None)
        if user_footer:
            final_caption += f"\n\n{user_footer}"

        video_file = message.video or message.document
        logger.info(f"Sending video with file_id {video_file.file_id} to {send_to}...")
        
        sent_msg = await client.send_video(
            chat_id=send_to,
            video=video_file.file_id,
            video_cover=data["cover_id"],
            video_start_timestamp=data.get("start_time", 0) or None,
            has_spoiler=bool(data.get("spoiler", False)),
            thumb=cover_path,
            caption=final_caption,
            parse_mode=enums.ParseMode.HTML,
            supports_streaming=True
        )
        logger.info(f"Video sent successfully! Message ID: {sent_msg.id}")
        
        # Delete old message
        try:
            await message.delete()
            logger.info("Old incoming video message deleted.")
        except Exception as e:
            logger.warning(f"Could not delete old message: {e}")
        
        if message.from_user:
            await send_log(client, message.from_user, sent_msg, "sɪɴɢʟᴇ ᴠɪᴅᴇᴏ ᴄᴏɴᴠᴇʀᴛᴇᴅ")
        await current_stats_db.update_one({"id": "global"}, {"$inc": {"converted": 1}}, upsert=True)
        if status_msg:
            await status_msg.delete()

    except Exception as e:
        logger.error(f"Video Processing Error for user {user_id}: {e}", exc_info=True)
        if status_msg:
            await status_msg.edit_text(f"<b>>  ᴇʀʀᴏʀ:</b> <code>{e}</code>")
    finally:
        if cover_path and os.path.exists(cover_path):
            os.remove(cover_path)

from pyrogram import raw, utils
from pyrogram.file_id import FileType

async def send_album_with_cover(client, chat_id, messages, cover_path, user_style, user_footer, rm_words_list, start_time=0, spoiler=False):
    peer = await client.resolve_peer(chat_id)
    vidcover_media = await client.invoke(
        raw.functions.messages.UploadMedia(
            peer=peer,
            media=raw.types.InputMediaUploadedPhoto(
                file=await client.save_file(cover_path)
            )
        )
    )
    vidcover_file = raw.types.InputPhoto(
        id=vidcover_media.photo.id,
        access_hash=vidcover_media.photo.access_hash,
        file_reference=vidcover_media.photo.file_reference
    )
    
    multi_media = []
    for msg in messages:
        caption = msg.caption or ""
        if rm_words_list:
            for word in rm_words_list:
                caption = caption.replace(word, "")
            while "  " in caption:
                caption = caption.replace("  ", " ")
        
        final_caption = apply_style(caption.strip(), user_style)
        if user_footer:
            final_caption += f"\n\n{user_footer}"
        
        video_file = msg.video or msg.document
        media = utils.get_input_media_from_file_id(video_file.file_id, FileType.VIDEO)
        media.video_cover = vidcover_file
        if start_time:
            media.video_timestamp = start_time
        if spoiler:
            media.spoiler = True
        
        parsed_text = await utils.parse_text_entities(client, final_caption, enums.ParseMode.HTML, None)
        multi_media.append(
            raw.types.InputSingleMedia(
                media=media,
                random_id=client.rnd_id(),
                **parsed_text
            )
        )
        
    rpc = raw.functions.messages.SendMultiMedia(
        peer=peer,
        multi_media=multi_media
    )
    r = await client.invoke(rpc, sleep_threshold=60)
    return r

async def process_album(client, group_id, chat_id=None):
    await asyncio.sleep(2)
    
    messages = ALBUM_CACHE.get(group_id)
    if not messages:
        return
    
    messages.sort(key=lambda x: x.id)
    
    first_msg = messages[0]
    chat_id = chat_id or first_msg.chat.id
    user_id = first_msg.from_user.id if first_msg.from_user else chat_id
    
    logger.info(f"Processing album of {len(messages)} videos for user {user_id} in chat {chat_id}")
    current_db, current_stats_db = get_db()

    data = await get_cover_data(current_db, chat_id, user_id)

    if not data or "cover_id" not in data:
        logger.warning(f"No cover found for album in chat {chat_id}")
        if first_msg.chat.type == enums.ChatType.PRIVATE:
            await client.send_message(user_id, "<b>>  ɴᴏ ᴄᴏᴠᴇʀ ꜰᴏᴜɴᴅ ꜰᴏʀ ᴀʟʙᴜᴍ. ᴘʟᴇᴀsᴇ sᴇɴᴅ ᴀ ᴘʜᴏᴛᴏ ꜰɪʀsᴛ.</b>")
        ALBUM_CACHE.pop(group_id, None)
        return

    status_msg = None
    if first_msg.chat.type == enums.ChatType.PRIVATE:
        status_msg = await client.send_message(user_id, f"<b>>  ᴘʀᴏᴄᴇssɪɴɢ ᴀʟʙᴜᴍ ({len(messages)} ᴠɪᴅᴇᴏs)... </b>")
        
    cover_path = None
    
    try:
        from plugins.connector import get_target_channel
        target_channel = await get_target_channel(user_id) if first_msg.chat.type == enums.ChatType.PRIVATE else None
        send_to = target_channel if target_channel else chat_id
        
        logger.info(f"Downloading cover for album...")
        cover_path = await client.download_media(data["cover_id"])
        user_style = data.get("style", "normal")
        user_footer = data.get("footer", None)
        rm_words_list = data.get("rm_words", [])
        
        logger.info(f"Sending media group album ({len(messages)} videos) with custom cover to {send_to}...")
        await send_album_with_cover(
            client=client,
            chat_id=send_to,
            messages=messages,
            cover_path=cover_path,
            user_style=user_style,
            user_footer=user_footer,
            rm_words_list=rm_words_list,
            start_time=data.get("start_time", 0) or 0,
            spoiler=bool(data.get("spoiler", False))
        )
        logger.info("Album sent successfully with cover as a single grouped album!")
        
        # Delete all old messages in the album
        for msg in messages:
            try:
                await msg.delete()
            except Exception as e:
                logger.warning(f"Could not delete album message: {e}")
        logger.info("Old incoming album messages deleted.")
        
        await current_stats_db.update_one({"id": "global"}, {"$inc": {"converted": len(messages)}}, upsert=True)
        if status_msg:
            await status_msg.delete()

    except Exception as e:
        logger.error(f"Album Processing Error for user {user_id}: {e}", exc_info=True)
        if status_msg:
            await client.send_message(user_id, f"<b>>  ᴀʟʙᴜᴍ ᴇʀʀᴏʀ:</b> <code>{e}</code>")
    finally:
        if cover_path and os.path.exists(cover_path):
            os.remove(cover_path)
        ALBUM_CACHE.pop(group_id, None)





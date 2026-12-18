# ────────────────────────
# ❖ ᴄᴏᴠᴇʀ ᴄʜᴀɴɢᴇʀ ʙᴏᴛ ❖
# ✦ ᴄʀᴇᴅɪᴛ: @DESIBOTZ
# ✦ ᴅᴇᴠᴇʟᴏᴘᴇʀ: @sheffysamra1bot
# ➜ ᴘʟᴇᴀsᴇ ᴅᴏ ɴᴏᴛ ᴄʜᴀɴɢᴇ ᴄʀᴇᴅɪᴛ
# ────────────────────────

import os
import time
import asyncio
import psutil
import datetime
from pyrogram import Client, filters, types, enums
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from motor.motor_asyncio import AsyncIOMotorClient
from config import MONGO_URI, START_IMG, FSUB_ID
from plugins.forcesubscribe import get_fsub_buttons

mongo_client = AsyncIOMotorClient(MONGO_URI)
db = mongo_client["cover_bot_db"]["user_covers"]
stats_db = mongo_client["cover_bot_db"]["bot_stats"]

BOT_START_TIME = time.time()

def get_uptime():
    total_seconds = int(time.time() - BOT_START_TIME)
    days = total_seconds // 86400
    hours = (total_seconds % 86400) // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    
    parts = []
    if days > 0:
        parts.append(f"{days}d")
    if hours > 0 or days > 0:
        parts.append(f"{hours}h")
    if minutes > 0 or hours > 0 or days > 0:
        parts.append(f"{minutes}m")
    parts.append(f"{seconds}s")
    
    return " ".join(parts)


def get_start_text(mention):
    return (
        f"<b>❖ ʜᴇʟʟᴏ {mention} ❖</b>\n"
        "────────────────────────\n"
        "<b>✦ ᴡᴇʟᴄᴏᴍᴇ ᴛᴏ ᴄᴏᴠᴇʀ ᴄʜᴀɴɢᴇʀ ʙᴏᴛ ✦</b>\n\n"
        "<blockquote>"
        "<b>❖ ᴋᴇʏ ғᴇᴀᴛᴜʀᴇs</b>\n"
        "➜ <b>ᴀᴜᴛᴏ ᴄᴏᴠᴇʀ ʀᴇᴘʟᴀᴄᴇ</b> — ɪɴsᴛᴀɴᴛ ᴄᴜsᴛᴏᴍ ᴛʜᴜᴍʙɴᴀɪʟ\n"
        "➜ <b>ᴀʟʙᴜᴍ & sɪɴɢʟᴇ ᴠɪᴅᴇᴏs</b> — ғᴜʟʟ ɢʀᴏᴜᴘᴇᴅ ᴍᴇᴅɪᴀ sᴜᴘᴘᴏʀᴛ\n"
        "➜ <b>ᴡᴏʀᴅ ʀᴇᴍᴏᴠᴇʀ</b> — ʀᴇᴍᴏᴠᴇ ᴜɴᴡᴀɴᴛᴇᴅ ʟɪɴᴋs & ᴛᴇxᴛs\n"
        "➜ <b>ᴄᴜsᴛᴏᴍ ғᴏᴏᴛᴇʀ & sᴛʏʟɪɴɢ</b> — ᴄᴜsᴛᴏᴍ ʙʀᴀɴᴅɪɴɢ\n"
        "➜ <b>ᴄʜᴀɴɴᴇʟ ᴀᴜᴛᴏ-ᴍᴏᴅᴇ</b> — ᴡᴏʀᴋs ᴅɪʀᴇᴄᴛʟʏ ɪɴ ᴄʜᴀɴɴᴇʟs"
        "</blockquote>\n\n"
        "<b>✦ ʜᴏᴡ ᴛᴏ ᴜsᴇ</b>\n"
        "<b>1.</b> sᴇɴᴅ ᴀɴʏ <b>ᴘʜᴏᴛᴏ</b> ᴛᴏ sᴇᴛ ʏᴏᴜʀ ᴛʜᴜᴍʙɴᴀɪʟ.\n"
        "<b>2.</b> sᴇɴᴅ ᴀɴʏ <b>ᴠɪᴅᴇᴏ</b> ᴏʀ <b>ᴀʟʙᴜᴍ</b>.\n"
        "<b>3.</b> ʙᴏᴛ ᴡɪʟʟ ɪɴsᴛᴀɴᴛʟʏ ᴀᴘᴘʟʏ ᴄᴏᴠᴇʀ & ʀᴇᴛᴜʀɴ ʏᴏᴜʀ ᴠɪᴅᴇᴏ!"
    )

def get_main_buttons():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("❖ sᴛʏʟᴇ", callback_data="style_menu", style=enums.ButtonStyle.PRIMARY),
            InlineKeyboardButton("✦ ʙᴏᴛ sᴛᴀᴛs", callback_data="show_stats", style=enums.ButtonStyle.SUCCESS)
        ],
        [
            InlineKeyboardButton("❖ ʜᴇʟᴘ & ᴄᴏᴍᴍᴀɴᴅs", callback_data="help_menu", style=enums.ButtonStyle.PRIMARY),
            InlineKeyboardButton("✦ sᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ", url="https://t.me/DesiBotzSupport", style=enums.ButtonStyle.SUCCESS)
        ],
        [
            InlineKeyboardButton("❖ ᴅᴇᴠᴇʟᴏᴘᴇʀ", url="https://t.me/sheffysamra1bot", style=enums.ButtonStyle.DANGER)
        ]
    ])


@Client.on_message(filters.command("start") & filters.private)
async def start(client, message):
    fsub = await get_fsub_buttons(client, message)
    if fsub:
        await message.reply_text(
            f"<b> ᴀᴄᴄᴇss ᴅᴇɴɪᴇᴅ!</b>\n\n"
            f"ʜᴇʟʟᴏ {message.from_user.mention},\n"
            f"ᴘʟᴇᴀsᴇ ᴊᴏɪɴ ᴏᴜʀ ᴄʜᴀɴɴᴇʟ ᴛᴏ ᴜsᴇ ᴛʜɪs ʙᴏᴛ.",
            reply_markup=fsub
        )
        return

    # Save user to DB
    try:
        await db.update_one({"user_id": message.from_user.id}, {"$set": {"active": True}}, upsert=True)
    except Exception:
        pass
    
    await message.reply_text(
        get_start_text(message.from_user.mention),
        reply_markup=get_main_buttons()
    )




@Client.on_message(filters.command("help") & filters.private)
async def help_command(client, message):
    text = (
        "<b>❖ ᴍᴀsᴛᴇʀ ɢᴜɪᴅᴇ & ᴀᴠᴀɪʟᴀʙʟᴇ ᴄᴏᴍᴍᴀɴᴅs ❖</b>\n"
        "────────────────────────\n\n"
        "<blockquote>"
        "<b>✦ ᴄᴏᴠᴇʀ</b>\n"
        "➜ sᴇɴᴅ ᴀɴʏ <b>ᴘʜᴏᴛᴏ</b> — ᴀᴜᴛᴏ-sᴀᴠᴇ ᴀs ᴄᴏᴠᴇʀ\n"
        "➜ <code>/showcover</code> — ᴠɪᴇᴡ sᴀᴠᴇᴅ ᴄᴏᴠᴇʀ\n"
        "➜ <code>/delcover</code> — ᴅᴇʟᴇᴛᴇ sᴀᴠᴇᴅ ᴄᴏᴠᴇʀ\n\n"
        "<b>✦ ᴄᴀᴘᴛɪᴏɴ</b>\n"
        "➜ <code>/rmwords word1, @channel</code> — ᴀᴜᴛᴏ-ʀᴇᴍᴏᴠᴇ ᴡᴏʀᴅs\n"
        "➜ <code>/rmwords view</code> — sᴇᴇ ʀᴇᴍᴏᴠᴇ ᴡᴏʀᴅs\n"
        "➜ <code>/rmwords reset</code> — ᴄʟᴇᴀʀ ʀᴇᴍᴏᴠᴇ ᴡᴏʀᴅs\n"
        "➜ <code>/setfooter your text</code> — ᴀᴅᴅ ᴛᴇxᴛ ᴀᴛ ʙᴏᴛᴛᴏᴍ\n"
        "➜ <code>/delfooter</code> — ʀᴇᴍᴏᴠᴇ ғᴏᴏᴛᴇʀ\n"
        "➜ ᴜsᴇ <b>sᴛʏʟᴇ</b> ʙᴜᴛᴛᴏɴ ᴛᴏ ᴄʜᴀɴɢᴇ ᴛᴇxᴛ ꜰᴏɴᴛ\n\n"
        "<b>✦ ᴠɪᴅᴇᴏ</b>\n"
        "➜ <code>/setstart 60</code> — sᴛᴀʀᴛ ᴠɪᴅᴇᴏ ꜰʀᴏᴍ 60 sᴇᴄᴏɴᴅs\n"
        "➜ <code>/setstart 0</code> — ᴛᴜʀɴ ᴏꜰꜰ, sᴛᴀʀᴛ ꜰʀᴏᴍ ʙᴇɢɪɴɴɪɴɢ\n\n"
        "<b>✦ ᴄʜᴀɴɴᴇʟ</b>\n"
        "➜ ᴀᴅᴅ ʙᴏᴛ ᴛᴏ ʏᴏᴜʀ ᴄʜᴀɴɴᴇʟ ᴀs <b>ᴀᴅᴍɪɴ</b>\n"
        "➜ ᴘᴏsᴛ ᴄᴏᴠᴇʀ ᴘʜᴏᴛᴏ ɪɴ ᴄʜᴀɴɴᴇʟ, ᴏʀ ᴜsᴇ sᴀᴠᴇᴅ ᴄᴏᴠᴇʀ\n"
        "➜ ɪɴᴄᴏᴍɪɴɢ ᴄʜᴀɴɴᴇʟ ᴠɪᴅᴇᴏs ᴡɪʟʟ ᴀᴜᴛᴏ-ᴘʀᴏᴄᴇss"
        "</blockquote>"
    )
    buttons = InlineKeyboardMarkup([[InlineKeyboardButton("➜ ʙᴀᴄᴋ ᴛᴏ ʜᴏᴍᴇ", callback_data="back_home", style=enums.ButtonStyle.DANGER)]])
    if isinstance(message, types.CallbackQuery):
        await message.message.edit_text(text, reply_markup=buttons)
    else:
        await message.reply_text(text, reply_markup=buttons)


@Client.on_callback_query(filters.regex("help_menu"))
async def help_callback(client, callback):
    await help_command(client, callback)

@Client.on_message(filters.command("rmwords") & filters.private)
async def rmwords_handler(client, message):
    user_id = message.from_user.id
    text = message.text
    args = text.split(None, 1)
    
    help_text = (
        "<b> ʀᴇᴍᴏᴠᴇ ᴡᴏʀᴅs sᴇᴛᴛɪɴɢs </b>\n\n"
        "> <b> ʜᴏᴡ ᴛᴏ ᴜsᴇ:</b>\n"
        ">  <code>/rmwords word1, word2, @channel</code>\n\n"
        "> <b> ᴏᴘᴛɪᴏɴs:</b>\n"
        ">  <code>/rmwords view</code> - sᴇᴇ ᴄᴜʀʀᴇɴᴛ ᴡᴏʀᴅs\n"
        ">  <code>/rmwords reset</code> - ʀᴇᴍᴏᴠᴇ ᴀʟʟ ᴡᴏʀᴅs"
    )

    if len(args) < 2:
        await message.reply_text(help_text)
        return
    
    input_str = args[1].strip()
    
    if input_str.lower() == "reset":
        await db.update_one({"user_id": user_id}, {"$set": {"rm_words": []}}, upsert=True)
        await message.reply_text("<b>>  ʀᴇᴍᴏᴠᴇ ᴡᴏʀᴅs ʟɪsᴛ ʜᴀs ʙᴇᴇɴ ʀᴇsᴇᴛ.</b>")
        return

    if input_str.lower() == "view":
        data = await db.find_one({"user_id": user_id})
        current_words = data.get("rm_words", []) if data else []
        if current_words:
            formatted_list = ", ".join([f"<code>{w}</code>" for w in current_words])
            await message.reply_text(f"<b> ᴄᴜʀʀᴇɴᴛ ᴡᴏʀᴅs ᴛᴏ ʀᴇᴍᴏᴠᴇ:</b>\n\n>  {formatted_list}")
        else:
            await message.reply_text("<b>>  ʏᴏᴜ ʜᴀᴠᴇɴ'ᴛ sᴇᴛ ᴀɴʏ ᴡᴏʀᴅs ʏᴇᴛ.</b>")
        return

    try:
        words_list = [w.strip() for w in input_str.split(",") if w.strip()]
        if not words_list:
            await message.reply_text("<b>>  ɪɴᴠᴀʟɪᴅ ɪɴᴘᴜᴛ. ᴘʟᴇᴀsᴇ sᴇᴘᴀʀᴀᴛᴇ ʙʏ ᴄᴏᴍᴍᴀs.</b>")
            return
        await db.update_one({"user_id": user_id}, {"$set": {"rm_words": words_list}}, upsert=True)
        preview = ", ".join([f"<code>{w}</code>" for w in words_list])
        await message.reply_text(f"<b> ᴡᴏʀᴅs sᴀᴠᴇᴅ sᴜᴄᴄᴇssꜰᴜʟʟʏ </b>\n\n>  ᴀᴜᴛᴏ-ʀᴇᴍᴏᴠɪɴɢ:\n>  {preview}")
    except Exception as e:
        await message.reply_text(f"<b>>  ᴇʀʀᴏʀ:</b> {e}")

@Client.on_message(filters.photo & (filters.private | filters.channel | filters.group))
async def auto_save_cover(client, message):
    chat_id = message.chat.id
    user_id = message.from_user.id if message.from_user else chat_id
    file_id = message.photo.file_id
    
    # Save for user in private and for channel in channel
    await db.update_one({"user_id": chat_id}, {"$set": {"cover_id": file_id}}, upsert=True)
    if user_id != chat_id:
        await db.update_one({"user_id": user_id}, {"$set": {"cover_id": file_id}}, upsert=True)
        
    await message.reply_text(
        "<b> ᴛʜᴜᴍʙɴᴀɪʟ sᴀᴠᴇᴅ sᴜᴄᴄᴇssꜰᴜʟʟʏ </b>\n\n"
        ">  ᴛʜɪs ɪᴍᴀɢᴇ ᴡɪʟʟ ɴᴏᴡ ʙᴇ ᴀᴜᴛᴏ-ᴀᴘᴘʟɪᴇᴅ ᴛᴏ ᴀʟʟ ᴠɪᴅᴇᴏs & ᴀʟʙᴜᴍs."
    )



@Client.on_message(filters.command("setstart") & filters.private)
async def set_start(client, message):
    usage = (
        "<b>❖ ᴠɪᴅᴇᴏ sᴛᴀʀᴛ ᴛɪᴍᴇ ❖</b>\n"
        "────────────────────────\n"
        "<blockquote>"
        "<b>✦ ᴡʜᴀᴛ ɪᴛ ᴅᴏᴇs</b>\n"
        "➜ ʏᴏᴜʀ ᴠɪᴅᴇᴏ ᴡɪʟʟ sᴛᴀʀᴛ ᴘʟᴀʏɪɴɢ ғʀᴏᴍ ᴛʜᴇ ᴛɪᴍᴇ ʏᴏᴜ sᴇᴛ, ɴᴏᴛ ғʀᴏᴍ ᴛʜᴇ ʙᴇɢɪɴɴɪɴɢ.\n"
        "➜ ᴜsᴇғᴜʟ ᴛᴏ sᴋɪᴘ ɪɴᴛʀᴏ, ʟᴏɢᴏ ᴏʀ ᴀɴʏ ᴜɴᴡᴀɴᴛᴇᴅ ᴘᴀʀᴛ.\n"
        "➜ ɴᴏ ᴅᴏᴡɴʟᴏᴀᴅ, ɴᴏ ᴜᴘʟᴏᴀᴅ — ɪɴsᴛᴀɴᴛ, ʟɪᴋᴇ ᴛʜᴇ ᴄᴏᴠᴇʀ.\n\n"
        "<b>✦ ʜᴏᴡ ᴛᴏ ᴜsᴇ</b>\n"
        "➜ <code>/setstart 60</code> — sᴛᴀʀᴛ ғʀᴏᴍ 60 sᴇᴄᴏɴᴅs (1 ᴍɪɴᴜᴛᴇ)\n"
        "➜ <code>/setstart 300</code> — sᴛᴀʀᴛ ғʀᴏᴍ 300 sᴇᴄᴏɴᴅs (5 ᴍɪɴᴜᴛᴇs)\n"
        "➜ <code>/setstart 0</code> — ᴛᴜʀɴ ᴏғғ, sᴛᴀʀᴛ ғʀᴏᴍ ʙᴇɢɪɴɴɪɴɢ\n"
        "➜ <code>/setstart</code> — sᴇᴇ ʏᴏᴜʀ ᴄᴜʀʀᴇɴᴛ sᴇᴛᴛɪɴɢ\n\n"
        "<b>✦ ɴᴏᴛᴇ</b>\n"
        "➜ ᴛɪᴍᴇ ɪs ᴀʟᴡᴀʏs ɪɴ <b>sᴇᴄᴏɴᴅs</b>. ᴛʜɪs sᴇᴛᴛɪɴɢ ᴀᴘᴘʟɪᴇs ᴛᴏ ᴇᴠᴇʀʏ ᴠɪᴅᴇᴏ ᴀɴᴅ ᴀʟʙᴜᴍ ʏᴏᴜ sᴇɴᴅ."
        "</blockquote>"
    )
    if len(message.command) < 2:
        data = await db.find_one({"user_id": message.from_user.id})
        curr = data.get("start_time", 0) if data else 0
        await message.reply_text(usage + f"\n\n<b>✦ ᴄᴜʀʀᴇɴᴛ sᴇᴛᴛɪɴɢ:</b> <code>{curr}</code> sᴇᴄᴏɴᴅs")
        return
    try:
        seconds = int(message.command[1])
        if seconds < 0:
            raise ValueError
    except ValueError:
        await message.reply_text("<b>✦ ᴘʟᴇᴀsᴇ ɢɪᴠᴇ ᴛɪᴍᴇ ɪɴ sᴇᴄᴏɴᴅs, ʟɪᴋᴇ</b> <code>/setstart 60</code>")
        return
    await db.update_one({"user_id": message.from_user.id}, {"$set": {"start_time": seconds}}, upsert=True)
    if seconds == 0:
        await message.reply_text("<b>❖ sᴛᴀʀᴛ ᴛɪᴍᴇ ᴛᴜʀɴᴇᴅ ᴏғғ ❖</b>\n\n➜ ᴠɪᴅᴇᴏs ᴡɪʟʟ ɴᴏᴡ sᴛᴀʀᴛ ғʀᴏᴍ ᴛʜᴇ ʙᴇɢɪɴɴɪɴɢ.")
    else:
        await message.reply_text(f"<b>❖ sᴛᴀʀᴛ ᴛɪᴍᴇ sᴇᴛ ❖</b>\n\n➜ ᴠɪᴅᴇᴏs ᴡɪʟʟ ɴᴏᴡ sᴛᴀʀᴛ ғʀᴏᴍ <code>{seconds}</code> sᴇᴄᴏɴᴅs.")

@Client.on_message(filters.command("setfooter") & filters.private)
async def set_footer(client, message):
    if len(message.command) < 2:
        await message.reply_text("<b>>  ᴜsᴀɢᴇ:</b> <code>/setfooter your text</code>")
        return
    footer_text = message.text.split(None, 1)[1]
    await db.update_one({"user_id": message.from_user.id}, {"$set": {"footer": footer_text}}, upsert=True)
    await message.reply_text(f"<b> ꜰᴏᴏᴛᴇʀ sᴇᴛ </b>\n\n>  {footer_text}")

@Client.on_message(filters.command("delfooter") & filters.private)
async def del_footer(client, message):
    await db.update_one({"user_id": message.from_user.id}, {"$unset": {"footer": ""}})
    await message.reply_text("<b>>  ᴄᴜsᴛᴏᴍ ꜰᴏᴏᴛᴇʀ ᴅᴇʟᴇᴛᴇᴅ.</b>")

@Client.on_message(filters.command("delcover") & filters.private)
async def delete_cover(client, message):
    await db.update_one({"user_id": message.from_user.id}, {"$unset": {"cover_id": ""}})
    await message.reply_text("<b>>  sᴀᴠᴇᴅ ᴄᴏᴠᴇʀ ᴅᴇʟᴇᴛᴇᴅ.</b>")

@Client.on_message(filters.command("showcover") & filters.private)
async def show_cover(client, message):
    data = await db.find_one({"user_id": message.from_user.id})
    if data and "cover_id" in data:
        await message.reply_photo(data["cover_id"], caption="<b> ʏᴏᴜʀ ᴄᴜʀʀᴇɴᴛ ᴄᴏᴠᴇʀ </b>")
    else:
        await message.reply_text("<b>>  ɴᴏ ᴄᴏᴠᴇʀ sᴇᴛ. sᴇɴᴅ ᴀ ᴘʜᴏᴛᴏ ꜰɪʀsᴛ.</b>")

STYLES = {"normal": "ɴᴏʀᴍᴀʟ", "bold": "ʙᴏʟᴅ", "italic": "ɪᴛᴀʟɪᴄ", "underline": "ᴜɴᴅᴇʀʟɪɴᴇ", "strike": "sᴛʀɪᴋᴇ", "mono": "ᴍᴏɴᴏ"}

@Client.on_callback_query(filters.regex("style_menu"))
async def style_menu(client, callback):
    user_id = callback.from_user.id
    data = await db.find_one({"user_id": user_id})
    curr = data.get("style", "normal") if data else "normal"
    spoiler_on = data.get("spoiler", False) if data else False
    
    buttons = []
    row = []
    for code, name in STYLES.items():
        text = f"✦ {name} (ᴀᴄᴛɪᴠᴇ)" if curr == code else f"❖ {name}"
        row.append(InlineKeyboardButton(text, callback_data=f"set_style_{code}", style=enums.ButtonStyle.SUCCESS if curr == code else enums.ButtonStyle.PRIMARY))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    
    spoiler_text = "✦ sᴘᴏɪʟᴇʀ ᴍᴏᴅᴇ: ᴏɴ" if spoiler_on else "❖ sᴘᴏɪʟᴇʀ ᴍᴏᴅᴇ: ᴏꜰꜰ"
    buttons.append([InlineKeyboardButton(spoiler_text, callback_data="toggle_spoiler", style=enums.ButtonStyle.SUCCESS if spoiler_on else enums.ButtonStyle.DANGER)])
    buttons.append([InlineKeyboardButton("➜ ʙᴀᴄᴋ ᴛᴏ ʜᴏᴍᴇ", callback_data="back_home", style=enums.ButtonStyle.DANGER)])

    text = (
        "<b>❖ sᴛʏʟᴇ sᴇᴛᴛɪɴɢs ❖</b>\n"
        "────────────────────────\n\n"
        "<blockquote>"
        "<b>✦ ᴄᴀᴘᴛɪᴏɴ sᴛʏʟᴇ</b>\n"
        "➜ sᴇʟᴇᴄᴛ ʏᴏᴜʀ ᴛᴇxᴛ ꜰᴏʀᴍᴀᴛᴛɪɴɢ sᴛʏʟᴇ ꜰᴏʀ ᴠɪᴅᴇᴏ ᴄᴀᴘᴛɪᴏɴs.\n\n"
        "<b>✦ sᴘᴏɪʟᴇʀ ᴍᴏᴅᴇ</b>\n"
        "➜ ᴏɴ — ᴄᴏᴠᴇʀ ᴡɪʟʟ ʙᴇ ʙʟᴜʀʀᴇᴅ, ᴛᴀᴘ ᴛᴏ sᴇᴇ.\n"
        "➜ ᴏꜰꜰ — ᴄᴏᴠᴇʀ ᴡɪʟʟ sʜᴏᴡ ɴᴏʀᴍᴀʟʟʏ."
        "</blockquote>"
    )
    await callback.edit_message_text(text, reply_markup=InlineKeyboardMarkup(buttons))

@Client.on_callback_query(filters.regex(r"^set_style_"))
async def set_style(client, callback):
    style = callback.data.replace("set_style_", "")
    await db.update_one({"user_id": callback.from_user.id}, {"$set": {"style": style}}, upsert=True)
    await style_menu(client, callback)

@Client.on_callback_query(filters.regex("toggle_spoiler"))
async def toggle_spoiler(client, callback):
    data = await db.find_one({"user_id": callback.from_user.id})
    curr = data.get("spoiler", False) if data else False
    await db.update_one({"user_id": callback.from_user.id}, {"$set": {"spoiler": not curr}}, upsert=True)
    await style_menu(client, callback)

@Client.on_callback_query(filters.regex("back_home"))
async def back_home(client, callback):
    await callback.edit_message_text(
        get_start_text(callback.from_user.mention),
        reply_markup=get_main_buttons()
    )

@Client.on_callback_query(filters.regex("show_stats"))
async def show_stats(client, callback):
    total = await db.count_documents({})
    stats = await stats_db.find_one({"id": "global"})
    converted = stats.get("converted", 0) if stats else 0
    uptime_str = get_uptime()
    ram = psutil.virtual_memory().percent
    
    text = (
        "<b> ʟɪᴠᴇ ʙᴏᴛ ᴘᴇʀꜰᴏʀᴍᴀɴᴄᴇ & sᴛᴀᴛɪsᴛɪᴄs</b>\n\n"
        "<blockquote>"
        f"•  <b>ᴛᴏᴛᴀʟ ᴜsᴇʀs:</b> <code>{total}</code>\n"
        f"•  <b>ᴠɪᴅᴇᴏs ᴄᴏɴᴠᴇʀᴛᴇᴅ:</b> <code>{converted}</code>\n"
        f"• ⏱ <b>ᴜᴘᴛɪᴍᴇ:</b> <code>{uptime_str}</code>\n"
        f"•  <b>ᴍᴇᴍᴏʀʏ (ʀᴀᴍ):</b> <code>{ram}%</code>"
        "</blockquote>\n\n"
        "<i> ʜɪɢʜ ᴘᴇʀꜰᴏʀᴍᴀɴᴄᴇ ᴄʟᴏᴜᴅ ᴀᴜᴛᴏᴍᴀᴛɪᴏɴ</i>"
    )
    buttons = InlineKeyboardMarkup([[InlineKeyboardButton("➜ ʙᴀᴄᴋ ᴛᴏ ʜᴏᴍᴇ", callback_data="back_home", style=enums.ButtonStyle.DANGER)]])
    await callback.edit_message_text(text, reply_markup=buttons)



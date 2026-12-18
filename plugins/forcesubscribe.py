# ────────────────────────
# ❖ ᴄᴏᴠᴇʀ ᴄʜᴀɴɢᴇʀ ʙᴏᴛ ❖
# ✦ ᴄʀᴇᴅɪᴛ: @DESIBOTZ
# ✦ ᴅᴇᴠᴇʟᴏᴘᴇʀ: @sheffysamra1bot
# ➜ ᴘʟᴇᴀsᴇ ᴅᴏ ɴᴏᴛ ᴄʜᴀɴɢᴇ ᴄʀᴇᴅɪᴛ
# ────────────────────────

from pyrogram import enums
from pyrogram.errors import UserNotParticipant
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import FSUB_ID

CHAT_CACHE = {}

async def get_fsub_buttons(client, message):
    if not FSUB_ID:
        return None
    
    channels = [FSUB_ID] if isinstance(FSUB_ID, int) else FSUB_ID
    btn = []
    
    for channel_id in channels:
        # Use cached chat info / invite link to avoid slow network lookups
        if channel_id in CHAT_CACHE:
            title, invite_link = CHAT_CACHE[channel_id]
        else:
            try:
                chat = await client.get_chat(channel_id)
                invite_link = chat.invite_link or await client.export_chat_invite_link(channel_id)
                title = chat.title or "Channel"
                CHAT_CACHE[channel_id] = (title, invite_link)
            except Exception:
                continue
        
        try:
            await client.get_chat_member(channel_id, message.from_user.id)
        except UserNotParticipant:
            btn.append([InlineKeyboardButton(f"❖ ᴊᴏɪɴ {title}", url=invite_link, style=enums.ButtonStyle.PRIMARY)])
        except Exception:
            pass
    
    if not btn:
        return None

    bot_username = client.me.username if getattr(client, "me", None) else (await client.get_me()).username
    if len(message.command) > 1:
        url = f"https://t.me/{bot_username}?start={message.command[1]}"
    else:
        url = f"https://t.me/{bot_username}?start=true"
    
    btn.append([InlineKeyboardButton("✦ ᴛʀʏ ᴀɢᴀɪɴ", url=url, style=enums.ButtonStyle.SUCCESS)])
    return InlineKeyboardMarkup(btn)

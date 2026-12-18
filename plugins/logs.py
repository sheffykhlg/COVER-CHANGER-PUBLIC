# ────────────────────────
# ❖ ᴄᴏᴠᴇʀ ᴄʜᴀɴɢᴇʀ ʙᴏᴛ ❖
# ✦ ᴄʀᴇᴅɪᴛ: @DESIBOTZ
# ✦ ᴅᴇᴠᴇʟᴏᴘᴇʀ: @sheffysamra1bot
# ➜ ᴘʟᴇᴀsᴇ ᴅᴏ ɴᴏᴛ ᴄʜᴀɴɢᴇ ᴄʀᴇᴅɪᴛ
# ────────────────────────

from config import LOG_CHANNEL
from pyrogram import Client, types

async def send_log(client, user, message, action, media_group=None):
    if not LOG_CHANNEL:
        return
    try:
        user_info = f"""
<b> #LOG_ENTRY</b>

<b> User:</b> {user.mention}
<b> User ID:</b> <code>{user.id}</code>
<b> Action:</b> {action}
"""
        # Agar Album (List of InputMedia) hai
        if isinstance(media_group, list):
            # Pehle caption bhejo info ke saath
            await client.send_message(LOG_CHANNEL, user_info)
            # Phir Album bhejo
            await client.send_media_group(chat_id=LOG_CHANNEL, media=media_group)
        
        # Agar Single Message hai
        else:
            await message.copy(
                chat_id=LOG_CHANNEL,
                caption=user_info
            )
    except Exception as e:
        print(f"Log Error: {e}")

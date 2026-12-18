# ────────────────────────
# ❖ ᴄᴏᴠᴇʀ ᴄʜᴀɴɢᴇʀ ʙᴏᴛ ❖
# ✦ ᴄʀᴇᴅɪᴛ: @DESIBOTZ
# ✦ ᴅᴇᴠᴇʟᴏᴘᴇʀ: @sheffysamra1bot
# ➜ ᴘʟᴇᴀsᴇ ᴅᴏ ɴᴏᴛ ᴄʜᴀɴɢᴇ ᴄʀᴇᴅɪᴛ
# ────────────────────────

import time
import asyncio
import datetime
from pyrogram import Client, filters
from pyrogram.errors import FloodWait, InputUserDeactivated, UserIsBlocked, PeerIdInvalid
from motor.motor_asyncio import AsyncIOMotorClient

from config import ADMIN_ID, MONGO_URI

mongo_client = AsyncIOMotorClient(MONGO_URI)
users_db = mongo_client["cover_bot_db"]["user_covers"]
groups_db = mongo_client["cover_bot_db"]["bot_groups"]

def get_readable_time(seconds):
    return str(datetime.timedelta(seconds=int(seconds)))

def get_progress_bar(current, total):
    percentage = current / total
    finished_length = int(percentage * 10)
    bar = "█" * finished_length + "▒" * (10 - finished_length)
    return f"[{bar}] {round(percentage * 100)}%"

async def send_msg(user_id, b_msg):
    try:
        await b_msg.copy(chat_id=user_id)
        return 200, None
    except FloodWait as e:
        await asyncio.sleep(e.value)
        return await send_msg(user_id, b_msg)
    except InputUserDeactivated:
        await users_db.delete_one({"user_id": user_id})
        return 400, "deleted"
    except UserIsBlocked:
        await users_db.delete_one({"user_id": user_id})
        return 400, "blocked"
    except PeerIdInvalid:
        await users_db.delete_one({"user_id": user_id})
        return 400, "invalid"
    except Exception:
        return 500, "failed"

@Client.on_message(filters.command("broadcast") & filters.user(ADMIN_ID) & filters.reply)
async def broadcast_users(bot, message):
    b_msg = message.reply_to_message
    sts = await message.reply_text(text='<b> ʙʀᴏᴀᴅᴄᴀsᴛ ɪɴɪᴛɪᴀʟɪᴢɪɴɢ...</b>')
    start_time = time.time()
    total_users = await users_db.count_documents({})
    done = 0
    blocked = 0
    deleted = 0
    failed = 0
    success = 0
    
    semaphore = asyncio.Semaphore(15)  # 15 concurrent fast workers
    
    async def worker(u_id):
        nonlocal done, blocked, deleted, failed, success
        async with semaphore:
            status, reason = await send_msg(u_id, b_msg)
            if status == 200:
                success += 1
            elif reason == "blocked":
                blocked += 1
            elif reason == "deleted":
                deleted += 1
            else:
                failed += 1
            done += 1
            
            if done % 25 == 0 or done == total_users:
                time_taken = time.time() - start_time
                speed = done / time_taken if time_taken > 0 else 0
                eta = (total_users - done) / speed if speed > 0 else 0
                progress_str = get_progress_bar(done, total_users)
                try:
                    await sts.edit(
                        f"<b> ꜰᴀsᴛ ʙʀᴏᴀᴅᴄᴀsᴛ ɪɴ ᴘʀᴏɢʀᴇss</b>\n\n"
                        f"<blockquote>"
                        f"{progress_str}\n\n"
                        f"•  <b>ᴛᴏᴛᴀʟ ᴜsᴇʀs:</b> <code>{total_users}</code>\n"
                        f"•  <b>ᴅᴇʟɪᴠᴇʀᴇᴅ:</b> <code>{success}</code>\n"
                        f"•  <b>ʙʟᴏᴄᴋᴇᴅ:</b> <code>{blocked}</code>\n"
                        f"•  <b>ᴅᴇʟᴇᴛᴇᴅ ᴀᴄᴄᴏᴜɴᴛs:</b> <code>{deleted}</code>\n"
                        f"•  <b>ꜰᴀɪʟᴇᴅ:</b> <code>{failed}</code>\n"
                        f"•  <b>sᴘᴇᴇᴅ:</b> <code>{round(speed, 1)} ᴜsᴇʀs/sᴇᴄ</code>\n"
                        f"•  <b>ᴇᴛᴀ:</b> <code>{get_readable_time(eta)}</code>"
                        f"</blockquote>"
                    )
                except Exception:
                    pass

    tasks = []
    async for user in users_db.find({}):
        tasks.append(worker(int(user['user_id'])))
        if len(tasks) >= 50:
            await asyncio.gather(*tasks)
            tasks = []
            
    if tasks:
        await asyncio.gather(*tasks)

    time_taken = get_readable_time(time.time() - start_time)
    await sts.edit(
        f"<b> ʙʀᴏᴀᴅᴄᴀsᴛ sᴜᴄᴄᴇssꜰᴜʟʟʏ ᴄᴏᴍᴘʟᴇᴛᴇᴅ!</b>\n\n"
        f"<blockquote>"
        f"• ⏱ <b>ᴛɪᴍᴇ ᴛᴀᴋᴇɴ:</b> <code>{time_taken}</code>\n"
        f"•  <b>ᴛᴏᴛᴀʟ ᴜsᴇʀs:</b> <code>{total_users}</code>\n"
        f"•  <b>sᴜᴄᴄᴇss:</b> <code>{success}</code>\n"
        f"•  <b>ʙʟᴏᴄᴋᴇᴅ:</b> <code>{blocked}</code>\n"
        f"•  <b>ᴅᴇʟᴇᴛᴇᴅ:</b> <code>{deleted}</code>\n"
        f"•  <b>ꜰᴀɪʟᴇᴅ:</b> <code>{failed}</code>"
        f"</blockquote>"
    )


@Client.on_message(filters.command("grp_broadcast") & filters.user(ADMIN_ID) & filters.reply)
async def broadcast_group(bot, message):
    b_msg = message.reply_to_message
    sts = await message.reply_text(text='<b> ɢʀᴏᴜᴘ ʙʀᴏᴀᴅᴄᴀsᴛ sᴛᴀʀᴛᴇᴅ...</b>')
    start_time = time.time()
    total_groups = await groups_db.count_documents({})
    done = 0
    failed = 0
    success = 0
    
    async for group in groups_db.find({}):
        group_id = int(group['chat_id'])
        try:
            await b_msg.copy(chat_id=group_id)
            success += 1
        except FloodWait as e:
            await asyncio.sleep(e.value)
            try:
                await b_msg.copy(chat_id=group_id)
                success += 1
            except:
                failed += 1
        except Exception:
            failed += 1
        done += 1
        if done % 20 == 0:
            time_taken = time.time() - start_time
            if time_taken > 0:
                speed = done / time_taken
                eta = (total_groups - done) / speed
                eta_str = get_readable_time(eta)
            else:
                eta_str = "ᴄᴀʟᴄᴜʟᴀᴛɪɴɢ..."
            progress_str = get_progress_bar(done, total_groups)
            try:
                await sts.edit(
                    f"<b> ɢʀᴏᴜᴘ ʙʀᴏᴀᴅᴄᴀsᴛ sᴛᴀᴛᴜs</b>\n\n"
                    f"{progress_str}\n\n"
                    f"<b> sᴜᴄᴄᴇss:</b> {success}\n"
                    f"<b> ꜰᴀɪʟᴇᴅ:</b> {failed}\n\n"
                    f"<b> ᴘʀᴏɢʀᴇss:</b> {done}/{total_groups}\n"
                    f"<b> ᴇᴛᴀ:</b> {eta_str}"
                )
            except:
                pass
    time_taken = get_readable_time(time.time() - start_time)
    await sts.edit(
        f"<b> ɢʀᴏᴜᴘ ʙʀᴏᴀᴅᴄᴀsᴛ ᴄᴏᴍᴘʟᴇᴛᴇᴅ</b>\n\n"
        f"<b>⏱ ᴛɪᴍᴇ ᴛᴀᴋᴇɴ:</b> {time_taken}\n"
        f"<b> ᴛᴏᴛᴀʟ ɢʀᴏᴜᴘs:</b> {total_groups}\n"
        f"<b> sᴜᴄᴄᴇss:</b> {success}\n"
        f"<b> ꜰᴀɪʟᴇᴅ:</b> {failed}"
    )

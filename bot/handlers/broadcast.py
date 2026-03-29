import asyncio
import os
from telegram import Update
from telegram.ext import ContextTypes
from telegram.error import TelegramError

from bot.database import get_all_chats, get_all_users

OWNER_ID = int(os.getenv("OWNER_ID", 0))
broadcast_active = {}
waiting_for_broadcast = {}


async def broadcast_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.message or not update.effective_user:
            return
        user = update.effective_user
        if user.id != OWNER_ID:
            await update.message.reply_text("This command is only for the owner.")
            return

        if update.message.reply_to_message:
            msg = update.message.reply_to_message
            await _do_broadcast(update, context, msg)
            return

        waiting_for_broadcast[user.id] = True
        await update.message.reply_text(
            "📢 Send the message you want to broadcast to all groups and users.\n"
            "Send /cancelbroadcast to cancel."
        )
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def handle_broadcast_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.message or not update.effective_user:
            return
        user = update.effective_user
        if user.id not in waiting_for_broadcast:
            return
        del waiting_for_broadcast[user.id]
        await _do_broadcast(update, context, update.message)
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def _do_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE, msg):
    user_id = update.effective_user.id
    broadcast_active[user_id] = True
    sent, failed = 0, 0
    chats = await get_all_chats()
    users = await get_all_users()
    targets = list(set(chats + users))

    status_msg = await update.message.reply_text(f"📢 Broadcasting... 0/{len(targets)}")

    for i, target_id in enumerate(targets):
        if not broadcast_active.get(user_id):
            await status_msg.edit_text(f"🛑 Broadcast cancelled.\nSent: {sent}\nFailed: {failed}")
            return
        try:
            await msg.copy(target_id)
            sent += 1
        except TelegramError:
            failed += 1
        if i % 20 == 0:
            try:
                await status_msg.edit_text(f"📢 Broadcasting... {i+1}/{len(targets)}\nSent: {sent} | Failed: {failed}")
            except Exception:
                pass
        await asyncio.sleep(0.05)

    broadcast_active.pop(user_id, None)
    await status_msg.edit_text(f"✅ Broadcast complete!\n\nSent: {sent}\nFailed: {failed}")


async def cancelbroadcast_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.effective_user:
            return
        user = update.effective_user
        if user.id != OWNER_ID:
            await update.message.reply_text("This command is only for the owner.")
            return
        broadcast_active[user.id] = False
        waiting_for_broadcast.pop(user.id, None)
        await update.message.reply_text("🛑 Broadcast cancelled.")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

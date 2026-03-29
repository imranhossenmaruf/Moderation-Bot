import asyncio
from telegram import Update
from telegram.ext import ContextTypes
from telegram.error import TelegramError

from bot.helpers import is_admin
from bot.database import get_setting, set_setting


async def setautodel_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.message or not update.effective_chat:
            return
        chat = update.effective_chat
        user = update.effective_user
        if chat.type == "private":
            await update.message.reply_text("This command only works in groups.")
            return
        if not await is_admin(context.bot, user.id, chat.id):
            await update.message.reply_text("You need to be an admin to use this.")
            return
        if not context.args:
            await update.message.reply_text("Usage: /setautodel <seconds> (0 to disable)")
            return
        try:
            secs = int(context.args[0])
        except ValueError:
            await update.message.reply_text("Please provide a valid number of seconds.")
            return
        if secs < 0:
            await update.message.reply_text("Seconds must be 0 or more.")
            return
        await set_setting(chat.id, "autodel_seconds", str(secs))
        if secs == 0:
            await update.message.reply_text("✅ Auto-delete disabled.")
        else:
            await update.message.reply_text(f"✅ Messages will be auto-deleted after {secs} seconds.")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def handle_autodel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.message or not update.effective_chat:
            return
        chat = update.effective_chat
        if chat.type == "private":
            return
        secs_str = await get_setting(chat.id, "autodel_seconds", "0")
        secs = int(secs_str)
        if secs <= 0:
            return
        msg = update.message
        asyncio.create_task(delete_after(context, chat.id, msg.message_id, secs))
    except Exception:
        pass


async def delete_after(context, chat_id: int, message_id: int, delay: int):
    await asyncio.sleep(delay)
    try:
        await context.bot.delete_message(chat_id, message_id)
    except TelegramError:
        pass

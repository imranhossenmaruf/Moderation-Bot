from telegram import Update
from telegram.ext import ContextTypes

from bot.helpers import is_admin, contains_link, is_media_message
from bot.database import get_setting, set_setting


LOCK_TYPES = ["links", "media"]


async def lock_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
            await update.message.reply_text(f"Usage: /lock <{'|'.join(LOCK_TYPES)}>")
            return
        lock_type = context.args[0].lower()
        if lock_type not in LOCK_TYPES:
            await update.message.reply_text(f"Unknown lock type. Options: {', '.join(LOCK_TYPES)}")
            return
        await set_setting(chat.id, f"lock_{lock_type}", "1")
        await update.message.reply_text(f"🔒 {lock_type.capitalize()} are now locked in this group.")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def unlock_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
            await update.message.reply_text(f"Usage: /unlock <{'|'.join(LOCK_TYPES)}>")
            return
        lock_type = context.args[0].lower()
        if lock_type not in LOCK_TYPES:
            await update.message.reply_text(f"Unknown lock type. Options: {', '.join(LOCK_TYPES)}")
            return
        await set_setting(chat.id, f"lock_{lock_type}", "0")
        await update.message.reply_text(f"🔓 {lock_type.capitalize()} are now allowed in this group.")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def check_locks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.message or not update.effective_chat:
            return
        chat = update.effective_chat
        msg = update.message
        if chat.type == "private":
            return

        user = update.effective_user
        if user and await is_admin(context.bot, user.id, chat.id):
            return

        if msg.text or msg.caption:
            text = msg.text or msg.caption or ""
            links_locked = await get_setting(chat.id, "lock_links", "0")
            if links_locked == "1" and contains_link(text):
                try:
                    await msg.delete()
                except Exception:
                    pass
                return

        media_locked = await get_setting(chat.id, "lock_media", "0")
        if media_locked == "1" and is_media_message(msg):
            try:
                await msg.delete()
            except Exception:
                pass
    except Exception:
        pass

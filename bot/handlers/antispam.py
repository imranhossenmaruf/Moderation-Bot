import hashlib
from telegram import Update
from telegram.ext import ContextTypes

from bot.helpers import is_admin, contains_link, send_log, format_user, get_mute_permissions
from bot.database import (
    check_duplicate_message, check_message_speed, add_warning,
    get_setting, reset_warnings
)
import os

LOG_CHANNEL_ID = int(os.getenv("LOG_CHANNEL_ID", 0))


async def antispam_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.message or not update.effective_chat or not update.effective_user:
            return
        chat = update.effective_chat
        user = update.effective_user
        msg = update.message

        if chat.type == "private":
            return
        if await is_admin(context.bot, user.id, chat.id):
            return
        if not msg.text:
            return

        text = msg.text.strip()

        text_hash = hashlib.md5(text.encode()).hexdigest()
        is_duplicate = await check_duplicate_message(chat.id, user.id, text_hash)
        if is_duplicate:
            try:
                await msg.delete()
            except Exception:
                pass
            count = await add_warning(user.id, chat.id)
            try:
                warn_msg = await context.bot.send_message(
                    chat.id,
                    f"⚠️ {format_user(user)} sent a duplicate message. Warning {count}/3",
                    parse_mode="Markdown"
                )
            except Exception:
                pass

            if count >= 3:
                await context.bot.restrict_chat_member(chat.id, user.id, get_mute_permissions())
                await reset_warnings(user.id, chat.id)
                try:
                    await context.bot.send_message(
                        chat.id,
                        f"🔇 {format_user(user)} has been muted for repeated duplicate messages.",
                        parse_mode="Markdown"
                    )
                except Exception:
                    pass
            return

        is_fast = await check_message_speed(chat.id, user.id, limit=8)
        if is_fast:
            try:
                await msg.delete()
            except Exception:
                pass
            count = await add_warning(user.id, chat.id)
            try:
                await context.bot.send_message(
                    chat.id,
                    f"⚠️ {format_user(user)} is sending messages too fast. Warning {count}/3",
                    parse_mode="Markdown"
                )
            except Exception:
                pass

            if count >= 3:
                await context.bot.restrict_chat_member(chat.id, user.id, get_mute_permissions())
                await reset_warnings(user.id, chat.id)
                try:
                    await context.bot.send_message(
                        chat.id,
                        f"🔇 {format_user(user)} muted for sending messages too fast.",
                        parse_mode="Markdown"
                    )
                except Exception:
                    pass
    except Exception:
        pass

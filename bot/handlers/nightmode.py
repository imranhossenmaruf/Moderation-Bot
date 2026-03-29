import asyncio
from datetime import datetime, timezone
from telegram import Update
from telegram.ext import ContextTypes

from bot.helpers import is_admin, get_mute_permissions, get_full_permissions
from bot.database import get_setting, set_setting

night_mode_tasks = {}


async def nightmode_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
            await update.message.reply_text("Usage: /nightmode on|off [start_hour end_hour]\nExample: /nightmode on 0 6")
            return

        mode = context.args[0].lower()
        if mode == "off":
            await set_setting(chat.id, "nightmode", "0")
            if chat.id in night_mode_tasks:
                night_mode_tasks[chat.id].cancel()
                del night_mode_tasks[chat.id]
            await update.message.reply_text("🌞 Night mode disabled.")
            return

        if mode == "on":
            start_hour = int(context.args[1]) if len(context.args) > 1 else 0
            end_hour = int(context.args[2]) if len(context.args) > 2 else 6
            await set_setting(chat.id, "nightmode", "1")
            await set_setting(chat.id, "nightmode_start", str(start_hour))
            await set_setting(chat.id, "nightmode_end", str(end_hour))

            if chat.id in night_mode_tasks:
                night_mode_tasks[chat.id].cancel()

            task = asyncio.create_task(night_mode_loop(context, chat.id, start_hour, end_hour))
            night_mode_tasks[chat.id] = task
            await update.message.reply_text(
                f"🌙 Night mode enabled ({start_hour:02d}:00 - {end_hour:02d}:00).\n"
                f"Messages will be restricted during those hours."
            )
        else:
            await update.message.reply_text("Usage: /nightmode on|off")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def night_mode_loop(context: ContextTypes.DEFAULT_TYPE, chat_id: int, start_hour: int, end_hour: int):
    while True:
        try:
            now_hour = datetime.now(timezone.utc).hour
            in_night = (
                (start_hour <= end_hour and start_hour <= now_hour < end_hour) or
                (start_hour > end_hour and (now_hour >= start_hour or now_hour < end_hour))
            )

            current_state = await get_setting(chat_id, "nightmode_active", "0")
            if in_night and current_state != "1":
                await context.bot.set_chat_permissions(chat_id, get_mute_permissions())
                await set_setting(chat_id, "nightmode_active", "1")
                try:
                    await context.bot.send_message(chat_id, "🌙 Night mode is now active. Chat is restricted.")
                except Exception:
                    pass
            elif not in_night and current_state == "1":
                await context.bot.set_chat_permissions(chat_id, get_full_permissions())
                await set_setting(chat_id, "nightmode_active", "0")
                try:
                    await context.bot.send_message(chat_id, "🌞 Night mode ended. Chat is now open.")
                except Exception:
                    pass
        except Exception:
            pass
        await asyncio.sleep(60)

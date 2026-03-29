from telegram import Update
from telegram.ext import ContextTypes

from bot.helpers import is_admin
from bot.database import set_log_channel


async def setlog_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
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

        if context.args:
            try:
                log_ch_id = int(context.args[0])
            except ValueError:
                await update.message.reply_text("Please provide a valid channel ID.")
                return
        else:
            await update.message.reply_text(
                "Usage: /setlog <channel_id>\n\n"
                "Make sure to add the bot as an admin in the log channel first!"
            )
            return

        await set_log_channel(chat.id, log_ch_id)
        await update.message.reply_text(f"✅ Log channel set to `{log_ch_id}`.", parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

import os
from telegram import Update
from telegram.ext import ContextTypes

from bot.database import get_stats

OWNER_ID = int(os.getenv("OWNER_ID", 0))


async def stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.message or not update.effective_user:
            return
        user = update.effective_user
        if user.id != OWNER_ID:
            await update.message.reply_text("This command is only for the owner.")
            return
        users, chats = await get_stats()
        await update.message.reply_text(
            f"📊 *Bot Statistics*\n\n"
            f"👥 Total Users: `{users}`\n"
            f"💬 Total Groups: `{chats}`",
            parse_mode="Markdown"
        )
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

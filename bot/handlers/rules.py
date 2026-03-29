from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from bot.helpers import is_admin
from bot.database import get_rules, set_rules


async def setrules_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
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

        text = None
        if update.message.reply_to_message:
            text = update.message.reply_to_message.text
        elif context.args:
            text = " ".join(context.args)

        if not text:
            await update.message.reply_text("Usage: /setrules <rules text> or reply to a message.")
            return

        await set_rules(chat.id, text)
        await update.message.reply_text("✅ Rules saved!")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def rules_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.message or not update.effective_chat:
            return
        chat = update.effective_chat
        rules_text = await get_rules(chat.id)

        keyboard = [[InlineKeyboardButton("📋 View Rules", callback_data="show_rules")]]

        if rules_text:
            await update.message.reply_text(
                f"📋 *Rules of {chat.title}*\n\n{rules_text}",
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
        else:
            await update.message.reply_text("No rules have been set for this group yet.")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

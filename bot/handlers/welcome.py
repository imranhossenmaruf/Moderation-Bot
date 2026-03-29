from telegram import Update
from telegram.ext import ContextTypes

from bot.helpers import is_admin
from bot.database import get_welcome, set_welcome, reset_welcome, register_user, register_chat


async def setwelcome_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
            await update.message.reply_text(
                "Usage: /setwelcome <message> or reply to a message.\n\n"
                "Supported variables:\n{name} - User's name\n{username} - @username\n{chat} - Group name"
            )
            return

        await set_welcome(chat.id, text)
        await update.message.reply_text("✅ Welcome message saved!")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def resetwelcome_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
        await reset_welcome(chat.id)
        await update.message.reply_text("✅ Welcome message removed.")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def on_new_member_welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.message or not update.effective_chat:
            return
        chat = update.effective_chat
        if chat.type == "private":
            return

        await register_chat(chat.id, chat.title or "Unknown")

        for member in update.message.new_chat_members:
            if member.is_bot:
                continue

            await register_user(member.id, member.username or "", member.first_name or "User")

            welcome_text = await get_welcome(chat.id)
            if welcome_text:
                name = member.first_name or "User"
                username = f"@{member.username}" if member.username else name
                text = welcome_text.replace("{name}", name).replace("{username}", username).replace("{chat}", chat.title or "this group")
                await update.message.reply_text(text, parse_mode="Markdown")
            else:
                await update.message.reply_text(
                    f"👋 Welcome to {chat.title}, {member.mention_markdown()}!",
                    parse_mode="Markdown"
                )
    except Exception:
        pass

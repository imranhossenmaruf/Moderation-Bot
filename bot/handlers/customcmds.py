from telegram import Update
from telegram.ext import ContextTypes

from bot.helpers import is_admin
from bot.database import get_custom_command, set_custom_command


async def setcmd_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
            await update.message.reply_text("Usage: /setcmd <command_name> <response text>")
            return

        cmd_name = context.args[0].lower().strip("/")
        response = None

        if len(context.args) > 1:
            response = " ".join(context.args[1:])
        elif update.message.reply_to_message:
            response = update.message.reply_to_message.text

        if not response:
            await update.message.reply_text(
                "Usage: /setcmd <command_name> <response>\n"
                "Or reply to a message with /setcmd <command_name>"
            )
            return

        await set_custom_command(chat.id, cmd_name, response)
        await update.message.reply_text(f"✅ Custom command `/{cmd_name}` saved!", parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def handle_custom_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.message or not update.effective_chat:
            return
        chat = update.effective_chat
        msg = update.message
        if not msg.text or not msg.text.startswith("/"):
            return
        cmd = msg.text.split()[0].lstrip("/").split("@")[0].lower()
        response = await get_custom_command(chat.id, cmd)
        if response:
            await msg.reply_text(response, parse_mode="Markdown")
    except Exception:
        pass

import os
from telegram import Update
from telegram.ext import ContextTypes

from bot.database import register_user, register_chat

OWNER_ID = int(os.getenv("OWNER_ID", 0))


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.message or not update.effective_user:
            return
        user = update.effective_user
        await register_user(user.id, user.username or "", user.first_name or "User")

        if update.effective_chat.type == "private":
            await update.message.reply_text(
                f"👋 Hello {user.first_name}!\n\n"
                f"I'm a powerful group management bot. Add me to your group and make me admin to get started!\n\n"
                f"*Key Features:*\n"
                f"🛡 Moderation (ban, mute, kick, warn)\n"
                f"🔒 Lock system (links, media)\n"
                f"🧠 Captcha for new members\n"
                f"👋 Custom welcome messages\n"
                f"📜 Group rules\n"
                f"🚫 Anti-spam\n"
                f"⏱ Auto-delete messages\n"
                f"🌙 Night mode\n"
                f"⚡ Custom commands\n\n"
                f"Use /help to see all commands.",
                parse_mode="Markdown"
            )
        else:
            await register_chat(update.effective_chat.id, update.effective_chat.title or "Unknown")
    except Exception as e:
        pass


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.message:
            return
        help_text = (
            "📖 *Commands List*\n\n"
            "*Moderation (Admin Only):*\n"
            "/ban - Ban a user (reply)\n"
            "/unban <user\\_id> - Unban a user\n"
            "/mute 10m/1h/1d - Mute a user (reply)\n"
            "/unmute - Unmute a user (reply)\n"
            "/kick - Kick a user (reply)\n"
            "/warn - Warn a user (reply)\n"
            "/warns - Check warnings (reply)\n"
            "/resetwarns - Reset warnings (reply)\n"
            "/del - Delete a message (reply)\n\n"
            "*Lock System (Admin Only):*\n"
            "/lock links|media - Lock links or media\n"
            "/unlock links|media - Unlock\n\n"
            "*Settings (Admin Only):*\n"
            "/setwelcome - Set welcome message\n"
            "/resetwelcome - Remove welcome message\n"
            "/setrules - Set group rules\n"
            "/rules - Show rules\n"
            "/setcmd - Set custom command\n"
            "/setlog <channel\\_id> - Set log channel\n"
            "/setautodel <secs> - Auto-delete messages\n"
            "/nightmode on|off - Enable night mode\n"
            "/language - Change bot language\n\n"
            "*Owner Only:*\n"
            "/broadcast - Send message to all\n"
            "/cancelbroadcast - Cancel broadcast\n"
            "/stats - View bot statistics"
        )
        await update.message.reply_text(help_text, parse_mode="Markdown")
    except Exception as e:
        pass


async def track_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.effective_user or not update.effective_chat:
            return
        user = update.effective_user
        chat = update.effective_chat
        await register_user(user.id, user.username or "", user.first_name or "User")
        if chat.type != "private":
            await register_chat(chat.id, chat.title or "Unknown")
    except Exception:
        pass

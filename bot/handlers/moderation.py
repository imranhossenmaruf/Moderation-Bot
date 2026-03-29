import os
from datetime import datetime, timezone
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from telegram.error import TelegramError

from bot.helpers import is_admin, parse_time, get_mute_permissions, get_full_permissions, format_user, send_log
from bot.database import add_warning, get_warnings, reset_warnings

OWNER_ID = int(os.getenv("OWNER_ID", 0))
LOG_CHANNEL_ID = int(os.getenv("LOG_CHANNEL_ID", 0))


async def ban_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
        if not update.message.reply_to_message:
            await update.message.reply_text("Reply to a user's message to ban them.")
            return
        target = update.message.reply_to_message.from_user
        if await is_admin(context.bot, target.id, chat.id):
            await update.message.reply_text("I cannot ban an admin.")
            return
        try:
            await update.message.reply_to_message.delete()
        except TelegramError:
            pass
        await context.bot.ban_chat_member(chat.id, target.id)
        await update.message.reply_text(
            f"🔨 {format_user(target)} has been permanently banned.",
            parse_mode="Markdown"
        )
        await send_log(
            context.bot, chat.id,
            f"🔨 *BAN*\nUser: {format_user(target)} (`{target.id}`)\nGroup: {chat.title}\nBy: {format_user(user)}",
            LOG_CHANNEL_ID
        )
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def unban_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
            await update.message.reply_text("Usage: /unban <user_id>")
            return
        try:
            target_id = int(context.args[0])
        except ValueError:
            await update.message.reply_text("Please provide a valid user ID.")
            return
        await context.bot.unban_chat_member(chat.id, target_id)
        await update.message.reply_text(f"✅ User `{target_id}` has been unbanned.", parse_mode="Markdown")
        await send_log(
            context.bot, chat.id,
            f"✅ *UNBAN*\nUser ID: `{target_id}`\nGroup: {chat.title}\nBy: {format_user(user)}",
            LOG_CHANNEL_ID
        )
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def mute_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
        if not update.message.reply_to_message:
            await update.message.reply_text("Reply to a user's message to mute them.")
            return
        target = update.message.reply_to_message.from_user
        if await is_admin(context.bot, target.id, chat.id):
            await update.message.reply_text("I cannot mute an admin.")
            return

        duration_str = context.args[0] if context.args else None
        until_date = None
        time_text = "permanently"

        if duration_str:
            seconds = parse_time(duration_str)
            if seconds is None:
                await update.message.reply_text("Invalid time format. Use: 10m, 1h, 2d")
                return
            until_date = datetime.now(timezone.utc).timestamp() + seconds
            time_text = f"for {duration_str}"

        await context.bot.restrict_chat_member(
            chat.id,
            target.id,
            get_mute_permissions(),
            until_date=until_date
        )
        await update.message.reply_text(
            f"🔇 {format_user(target)} has been muted {time_text}.",
            parse_mode="Markdown"
        )
        await send_log(
            context.bot, chat.id,
            f"🔇 *MUTE*\nUser: {format_user(target)} (`{target.id}`)\nDuration: {time_text}\nGroup: {chat.title}\nBy: {format_user(user)}",
            LOG_CHANNEL_ID
        )
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def unmute_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
        if not update.message.reply_to_message:
            await update.message.reply_text("Reply to a user's message to unmute them.")
            return
        target = update.message.reply_to_message.from_user
        await context.bot.restrict_chat_member(chat.id, target.id, get_full_permissions())
        await update.message.reply_text(
            f"🔊 {format_user(target)} has been unmuted.",
            parse_mode="Markdown"
        )
        await send_log(
            context.bot, chat.id,
            f"🔊 *UNMUTE*\nUser: {format_user(target)} (`{target.id}`)\nGroup: {chat.title}\nBy: {format_user(user)}",
            LOG_CHANNEL_ID
        )
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def kick_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
        if not update.message.reply_to_message:
            await update.message.reply_text("Reply to a user's message to kick them.")
            return
        target = update.message.reply_to_message.from_user
        if await is_admin(context.bot, target.id, chat.id):
            await update.message.reply_text("I cannot kick an admin.")
            return
        await context.bot.ban_chat_member(chat.id, target.id)
        await context.bot.unban_chat_member(chat.id, target.id)
        await update.message.reply_text(
            f"👢 {format_user(target)} has been kicked.",
            parse_mode="Markdown"
        )
        await send_log(
            context.bot, chat.id,
            f"👢 *KICK*\nUser: {format_user(target)} (`{target.id}`)\nGroup: {chat.title}\nBy: {format_user(user)}",
            LOG_CHANNEL_ID
        )
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def warn_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
        if not update.message.reply_to_message:
            await update.message.reply_text("Reply to a user's message to warn them.")
            return
        target = update.message.reply_to_message.from_user
        if await is_admin(context.bot, target.id, chat.id):
            await update.message.reply_text("Cannot warn an admin.")
            return

        count = await add_warning(target.id, chat.id)
        await update.message.reply_text(
            f"⚠️ {format_user(target)} has been warned. Warnings: {count}/3",
            parse_mode="Markdown"
        )

        if count >= 3:
            try:
                await context.bot.restrict_chat_member(chat.id, target.id, get_mute_permissions())
                await update.message.reply_text(
                    f"🔇 {format_user(target)} reached 3 warnings and has been muted.",
                    parse_mode="Markdown"
                )
                await reset_warnings(target.id, chat.id)
            except TelegramError:
                pass

        await send_log(
            context.bot, chat.id,
            f"⚠️ *WARN*\nUser: {format_user(target)} (`{target.id}`)\nWarnings: {count}/3\nGroup: {chat.title}\nBy: {format_user(user)}",
            LOG_CHANNEL_ID
        )
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def warns_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.message or not update.effective_chat:
            return
        chat = update.effective_chat
        if chat.type == "private":
            await update.message.reply_text("This command only works in groups.")
            return
        if not update.message.reply_to_message:
            await update.message.reply_text("Reply to a user's message to check their warnings.")
            return
        target = update.message.reply_to_message.from_user
        count = await get_warnings(target.id, chat.id)
        await update.message.reply_text(
            f"⚠️ {format_user(target)} has {count}/3 warnings.",
            parse_mode="Markdown"
        )
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def resetwarns_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
        if not update.message.reply_to_message:
            await update.message.reply_text("Reply to a user's message to reset their warnings.")
            return
        target = update.message.reply_to_message.from_user
        await reset_warnings(target.id, chat.id)
        await update.message.reply_text(
            f"✅ Warnings for {format_user(target)} have been reset.",
            parse_mode="Markdown"
        )
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def del_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
        if not update.message.reply_to_message:
            await update.message.reply_text("Reply to a message to delete it.")
            return
        await update.message.reply_to_message.delete()
        await update.message.delete()
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

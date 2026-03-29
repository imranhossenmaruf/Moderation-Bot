import asyncio
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from telegram.error import TelegramError


pending_captchas = {}


async def on_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.message or not update.effective_chat:
            return
        chat = update.effective_chat
        if chat.type == "private":
            return

        for member in update.message.new_chat_members:
            if member.is_bot:
                continue

            a, b = random.randint(1, 10), random.randint(1, 10)
            answer = a + b
            pending_captchas[(chat.id, member.id)] = answer

            keyboard = [
                [
                    InlineKeyboardButton(str(answer), callback_data=f"captcha_{member.id}_{answer}_correct"),
                    InlineKeyboardButton(str(answer + random.randint(1, 5)), callback_data=f"captcha_{member.id}_{answer}_wrong"),
                    InlineKeyboardButton(str(abs(answer - random.randint(1, 5))), callback_data=f"captcha_{member.id}_{answer}_wrong"),
                ]
            ]
            random.shuffle(keyboard[0])

            msg = await update.message.reply_text(
                f"👋 Welcome {member.mention_markdown()}!\n\n"
                f"To verify you're human, solve this:\n\n"
                f"**What is {a} + {b}?**\n\n"
                f"You have 60 seconds to answer.",
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode="Markdown"
            )

            context.application.create_task(
                kick_if_unverified(context, chat.id, member.id, msg.message_id, 60)
            )
    except Exception:
        pass


async def kick_if_unverified(context: ContextTypes.DEFAULT_TYPE, chat_id: int, user_id: int, msg_id: int, timeout: int):
    await asyncio.sleep(timeout)
    if (chat_id, user_id) in pending_captchas:
        try:
            await context.bot.ban_chat_member(chat_id, user_id)
            await context.bot.unban_chat_member(chat_id, user_id)
        except TelegramError:
            pass
        try:
            await context.bot.delete_message(chat_id, msg_id)
        except TelegramError:
            pass
        pending_captchas.pop((chat_id, user_id), None)


async def captcha_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        await query.answer()

        data = query.data
        if not data.startswith("captcha_"):
            return

        parts = data.split("_")
        target_user_id = int(parts[1])
        result = parts[3]

        if query.from_user.id != target_user_id:
            await query.answer("This captcha isn't for you!", show_alert=True)
            return

        chat_id = query.message.chat.id

        if result == "correct":
            pending_captchas.pop((chat_id, target_user_id), None)
            await query.edit_message_text(
                f"✅ {query.from_user.mention_markdown()} has been verified!",
                parse_mode="Markdown"
            )
        else:
            pending_captchas.pop((chat_id, target_user_id), None)
            try:
                await context.bot.ban_chat_member(chat_id, target_user_id)
                await context.bot.unban_chat_member(chat_id, target_user_id)
            except TelegramError:
                pass
            await query.edit_message_text(
                f"❌ Wrong answer! {query.from_user.mention_markdown()} has been kicked.",
                parse_mode="Markdown"
            )
    except Exception:
        pass

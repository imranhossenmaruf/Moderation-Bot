from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from bot.helpers import is_admin
from bot.database import get_language, set_language

LANGUAGES = {
    "en": "🇬🇧 English",
    "bn": "🇧🇩 Bangla"
}


async def language_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.message or not update.effective_chat:
            return
        chat = update.effective_chat
        user = update.effective_user
        if not await is_admin(context.bot, user.id, chat.id):
            await update.message.reply_text("You need to be an admin to change the language.")
            return
        current = await get_language(chat.id)
        keyboard = [
            [InlineKeyboardButton(label + (" ✓" if code == current else ""), callback_data=f"setlang_{code}")]
            for code, label in LANGUAGES.items()
        ]
        await update.message.reply_text(
            "🌐 Select bot language for this group:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


async def language_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        await query.answer()

        if not query.data.startswith("setlang_"):
            return

        user = query.from_user
        chat = query.message.chat
        if not await is_admin(context.bot, user.id, chat.id):
            await query.answer("You need to be an admin.", show_alert=True)
            return

        lang = query.data.replace("setlang_", "")
        if lang not in LANGUAGES:
            return

        await set_language(chat.id, lang)
        lang_name = LANGUAGES[lang]
        await query.edit_message_text(f"✅ Language set to {lang_name}")
    except Exception:
        pass

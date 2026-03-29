import os
import logging
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)

from bot.database import init_db

from bot.handlers.general import start_cmd, help_cmd, track_messages
from bot.handlers.moderation import (
    ban_cmd, unban_cmd, mute_cmd, unmute_cmd, kick_cmd,
    warn_cmd, warns_cmd, resetwarns_cmd, del_cmd
)
from bot.handlers.locks import lock_cmd, unlock_cmd, check_locks
from bot.handlers.captcha import on_new_member, captcha_callback
from bot.handlers.welcome import setwelcome_cmd, resetwelcome_cmd, on_new_member_welcome
from bot.handlers.rules import setrules_cmd, rules_cmd
from bot.handlers.broadcast import broadcast_cmd, cancelbroadcast_cmd, handle_broadcast_message, waiting_for_broadcast
from bot.handlers.stats import stats_cmd
from bot.handlers.language import language_cmd, language_callback
from bot.handlers.nightmode import nightmode_cmd
from bot.handlers.autodel import setautodel_cmd, handle_autodel
from bot.handlers.logchannel import setlog_cmd
from bot.handlers.customcmds import setcmd_cmd, handle_custom_command
from bot.handlers.antispam import antispam_handler

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

OWNER_ID = int(os.getenv("OWNER_ID", 0))


class BroadcastFilter(filters.MessageFilter):
    def filter(self, message):
        if not message.from_user:
            return False
        return message.from_user.id in waiting_for_broadcast and message.from_user.id == OWNER_ID


async def post_init(application):
    await init_db()
    logger.info("Database initialized.")


def main():
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("BOT_TOKEN is not set.")

    app = (
        Application.builder()
        .token(token)
        .post_init(post_init)
        .build()
    )

    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("help", help_cmd))

    app.add_handler(CommandHandler("ban", ban_cmd))
    app.add_handler(CommandHandler("unban", unban_cmd))
    app.add_handler(CommandHandler("mute", mute_cmd))
    app.add_handler(CommandHandler("unmute", unmute_cmd))
    app.add_handler(CommandHandler("kick", kick_cmd))
    app.add_handler(CommandHandler("warn", warn_cmd))
    app.add_handler(CommandHandler("warns", warns_cmd))
    app.add_handler(CommandHandler("resetwarns", resetwarns_cmd))
    app.add_handler(CommandHandler("del", del_cmd))

    app.add_handler(CommandHandler("lock", lock_cmd))
    app.add_handler(CommandHandler("unlock", unlock_cmd))

    app.add_handler(CommandHandler("setwelcome", setwelcome_cmd))
    app.add_handler(CommandHandler("resetwelcome", resetwelcome_cmd))
    app.add_handler(CommandHandler("setrules", setrules_cmd))
    app.add_handler(CommandHandler("rules", rules_cmd))

    app.add_handler(CommandHandler("broadcast", broadcast_cmd))
    app.add_handler(CommandHandler("cancelbroadcast", cancelbroadcast_cmd))

    app.add_handler(CommandHandler("stats", stats_cmd))
    app.add_handler(CommandHandler("language", language_cmd))
    app.add_handler(CommandHandler("nightmode", nightmode_cmd))
    app.add_handler(CommandHandler("setautodel", setautodel_cmd))
    app.add_handler(CommandHandler("setlog", setlog_cmd))
    app.add_handler(CommandHandler("setcmd", setcmd_cmd))

    app.add_handler(CallbackQueryHandler(captcha_callback, pattern=r"^captcha_"))
    app.add_handler(CallbackQueryHandler(language_callback, pattern=r"^setlang_"))

    new_member_filter = filters.StatusUpdate.NEW_CHAT_MEMBERS
    app.add_handler(MessageHandler(new_member_filter, on_new_member_welcome), group=1)
    app.add_handler(MessageHandler(new_member_filter, on_new_member), group=2)

    broadcast_filter = BroadcastFilter()
    app.add_handler(MessageHandler(broadcast_filter & ~filters.COMMAND, handle_broadcast_message), group=3)

    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, track_messages), group=4)
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, check_locks), group=5)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, antispam_handler), group=6)
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle_autodel), group=7)
    app.add_handler(MessageHandler(filters.COMMAND & filters.ChatType.GROUPS, handle_custom_command), group=8)

    logger.info("Bot started. Polling...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()

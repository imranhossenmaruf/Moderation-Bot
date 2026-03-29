import re
from datetime import timedelta
from telegram import Bot, ChatPermissions
from telegram.error import TelegramError


def parse_time(time_str: str):
    """Parse time strings like 10m, 1h, 2d into seconds."""
    match = re.match(r'^(\d+)([mhd])$', time_str.lower())
    if not match:
        return None
    value, unit = int(match.group(1)), match.group(2)
    if unit == 'm':
        return timedelta(minutes=value).total_seconds()
    elif unit == 'h':
        return timedelta(hours=value).total_seconds()
    elif unit == 'd':
        return timedelta(days=value).total_seconds()
    return None


def get_mute_permissions():
    """Return permissions that restrict messaging."""
    return ChatPermissions(
        can_send_messages=False,
        can_send_audios=False,
        can_send_documents=False,
        can_send_photos=False,
        can_send_videos=False,
        can_send_video_notes=False,
        can_send_voice_notes=False,
        can_send_polls=False,
        can_send_other_messages=False,
        can_add_web_page_previews=False,
    )


def get_full_permissions():
    """Return full permissions."""
    return ChatPermissions(
        can_send_messages=True,
        can_send_audios=True,
        can_send_documents=True,
        can_send_photos=True,
        can_send_videos=True,
        can_send_video_notes=True,
        can_send_voice_notes=True,
        can_send_polls=True,
        can_send_other_messages=True,
        can_add_web_page_previews=True,
    )


async def is_admin(bot: Bot, user_id: int, chat_id: int) -> bool:
    """Check if a user is an admin in a chat."""
    try:
        import os
        owner_id = int(os.getenv("OWNER_ID", 0))
        if user_id == owner_id:
            return True
        member = await bot.get_chat_member(chat_id, user_id)
        return member.status in ("administrator", "creator")
    except TelegramError:
        return False


def contains_link(text: str) -> bool:
    """Detect URLs in text."""
    url_pattern = re.compile(
        r'(https?://|www\.|t\.me/|@\w+)',
        re.IGNORECASE
    )
    return bool(url_pattern.search(text))


def is_media_message(message) -> bool:
    """Check if a message contains media."""
    return bool(
        message.photo or
        message.video or
        message.sticker or
        message.animation or
        message.audio or
        message.document or
        message.voice or
        message.video_note
    )


def format_user(user) -> str:
    """Format user mention."""
    name = user.first_name or "User"
    if user.username:
        return f"@{user.username}"
    return f"[{name}](tg://user?id={user.id})"


async def send_log(bot: Bot, chat_id: int, message: str, global_log_id=None):
    """Send a log message to the chat's log channel."""
    from bot.database import get_log_channel
    import os
    log_ch = await get_log_channel(chat_id)
    global_ch = global_log_id or int(os.getenv("LOG_CHANNEL_ID", 0))
    for ch in set(filter(None, [log_ch, global_ch])):
        try:
            await bot.send_message(ch, message, parse_mode="Markdown")
        except TelegramError:
            pass

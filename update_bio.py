import os
import re
from datetime import datetime
from zoneinfo import ZoneInfo
from telethon.sync import TelegramClient
from telethon.sessions import StringSession
from telethon.tl.functions.users import GetFullUserRequest
from telethon.tl.functions.account import UpdateProfileRequest

CLOCK = re.compile(r'^🕒 \d{2}:\d{2} \(UTC[+-]\d{1,2}(?::\d{2})?\) [☀🌙]\ufe0f?$', re.MULTILINE)

def render(existing, now, limit):
    offset = int(now.utcoffset().total_seconds() // 60)
    sign = '+' if offset >= 0 else '-'
    hours, minutes = divmod(abs(offset), 60)
    zone = f'UTC{sign}{hours}' + (f':{minutes:02d}' if minutes else '')
    emoji = '☀️' if 6 <= now.hour < 18 else '🌙'
    rounded_hour = now.hour - now.hour % 2
    clock = f'🕒 {rounded_hour:02d}:00 ({zone}) {emoji}'
    if CLOCK.search(existing):
        candidate = CLOCK.sub(lambda _: clock, existing, count=1)
    else:
        candidate = existing + ('\n' if existing else '') + clock
        notice = 'Updated every 2h'
        if notice not in candidate.splitlines():
            candidate += '\n' + notice
    # Conservative UTF-16 budget, including emoji and newlines.
    if len(candidate.encode('utf-16-le')) // 2 > limit:
        return None
    return candidate

def main():
    now = datetime.now(ZoneInfo(os.environ['BIO_TIMEZONE']))
    client = TelegramClient(StringSession(os.environ['TELEGRAM_SESSION']), int(os.environ['TELEGRAM_API_ID']), os.environ['TELEGRAM_API_HASH'])
    client.connect()
    try:
        if not client.is_user_authorized():
            raise RuntimeError('Telegram session is not authorized')
        me = client.get_me()
        if me is None or me.bot:
            raise RuntimeError('A personal Telegram session is required')
        existing = client(GetFullUserRequest(me)).full_user.about or ''
        candidate = render(existing, now, 140 if me.premium else 70)
        if candidate is None:
            print('Skipped: insufficient bio space. Shorten your bio in Telegram.')
        elif candidate == existing:
            print('No change needed.')
        else:
            client(UpdateProfileRequest(about=candidate))
            print('Bio updated successfully.')
    finally:
        client.disconnect()

if __name__ == '__main__':
    main()

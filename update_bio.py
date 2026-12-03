
import os
import re
from datetime import datetime
from zoneinfo import ZoneInfo
from telethon.sync import TelegramClient
from telethon.sessions import StringSession
from telethon.tl.functions.users import GetFullUserRequest
from telethon.tl.functions.account import UpdateProfileRequest

CLOCK = re.compile(
    r'^🕒 \d{2}:\d{2} \(UTC[+-]\d{1,2}(?::\d{2})?\) [☀🌙]\ufe0f?$'
)

NOTICE = 'Updated every 2 hours'

def render(existing, now, limit):
    offset = int(now.utcoffset().total_seconds() // 60)
    sign = '+' if offset >= 0 else '-'
    hours, minutes = divmod(abs(offset), 60)
    zone = f'UTC{sign}{hours}'
    if minutes:
        zone += f':{minutes:02d}'

    emoji = '☀️' if 6 <= now.hour < 18 else '🌙'
    clock = f'🕒 {now:%H}:00 ({zone}) {emoji}'

    cleaned = re.sub(
    r'🕒\s*\d{1,2}:\d{2}\s*\(UTC[^)]*\)\s*[☀🌙]\ufe0f?',
    '',
    existing
    )
    
    cleaned = re.sub(
        r'Updated every 2(?: hours|h)',
        '',
        cleaned,
        flags=re.IGNORECASE
    )
    
    lines = [
        line.strip()
        for line in cleaned.splitlines()
        if line.strip()
    ]

    fixed = '\n'.join(lines).strip()
    candidate = '\u2028'.join(
        part for part in [fixed, clock, NOTICE] if part
    )

    if len(candidate.encode('utf-16-le')) // 2 > limit:
        return None

    return candidate

def main():
    now = datetime.now(ZoneInfo(os.environ['BIO_TIMEZONE']))

    client = TelegramClient(
        StringSession(os.environ['TELEGRAM_SESSION']),
        int(os.environ['TELEGRAM_API_ID']),
        os.environ['TELEGRAM_API_HASH']
    )

    client.connect()

    try:
        if not client.is_user_authorized():
            raise RuntimeError('Telegram session is not authorized')

        me = client.get_me()

        if me is None or me.bot:
            raise RuntimeError('Personal account required')

        existing = client(
            GetFullUserRequest(me)
        ).full_user.about or ''

        candidate = render(
            existing, now, 140 if me.premium else 70
        )

        if candidate is None:
            print('Skipped: insufficient bio space.')
        elif candidate == existing:
            print('No change needed.')
        else:
            client(UpdateProfileRequest(about=candidate))
            print('Bio updated successfully.')

    finally:
        client.disconnect()

if __name__ == '__main__':
    main()

from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

def today():
    return datetime.now(timezone(timedelta(hours=5))).date()

def money(value):
    return f"{value:,}".replace(",", " ") + " ₽"

def browser_token(value):
    if value:
        try:
            token = UUID(value)
            if token.version == 4:
                return str(token)
        except ValueError:
            pass
    return str(uuid4())

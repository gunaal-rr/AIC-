from datetime import datetime, timedelta


def is_within_days(date, days: int = 7):
    if not date:
        return False

    return datetime.utcnow() - date < timedelta(days=days)
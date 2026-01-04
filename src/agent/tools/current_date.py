from datetime import datetime


def get_current_date() -> str:
    return datetime.utcnow().isoformat()
from typing import Dict, Optional
from src.types.types import TimeScope
from datetime import datetime


def timescope_to_metadata(time_scope: Optional[TimeScope]) -> Dict:
    """
    Convert TimeScope into a metadata filter dictionary.
    This function does NOT know anything about Chroma.
    """
    if not time_scope:
        return {}

    if time_scope.type == "DATE_RANGE":
        try:
            start, end = map(str.strip, time_scope.value.split("to"))

            start_ts = int(datetime.fromisoformat(start).timestamp())
            end_ts = int(datetime.fromisoformat(end).timestamp())

            return {
                "$and": [
                    {"commit_ts": {"$gte": start_ts}},
                    {"commit_ts": {"$lte": end_ts}},
                ]
            }
        except Exception:
            return {}

    return {}

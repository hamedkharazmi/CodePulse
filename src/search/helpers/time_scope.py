from typing import Dict, Optional
from src.types.types import TimeScope


def timescope_to_metadata(time_scope: Optional[TimeScope]) -> Dict:
    """
    Convert TimeScope into a metadata filter dictionary.
    This function does NOT know anything about Chroma.
    """
    if not time_scope:
        return {}

    filters = {}

    if time_scope.type == "COMMITS":
        filters["last_n_commits"] = int(time_scope.value)

    elif time_scope.type == "DATE_RANGE":
        try:
            start, end = map(str.strip, time_scope.value.split("to"))
            filters["start_date"] = start
            filters["end_date"] = end
        except ValueError:
            pass

    elif time_scope.type == "TAG":
        filters["since_tag"] = time_scope.value

    return filters

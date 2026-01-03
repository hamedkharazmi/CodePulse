from typing import Dict, List


def apply_metadata_filters(
    documents: List[Dict],
    filters: Dict
) -> List[Dict]:
    """
    Apply metadata-based constraints AFTER semantic search.
    """
    if not filters:
        return documents

    filtered = []

    for doc in documents:
        meta = doc["metadata"]
        include = True

        # Last N commits
        if "last_n_commits" in filters:
            commit_index = int(meta.get("index", 0))
            if commit_index > filters["last_n_commits"]:
                include = False

        # Date range
        commit_date = meta.get("date")
        if commit_date:
            if "start_date" in filters and commit_date < filters["start_date"]:
                include = False
            if "end_date" in filters and commit_date > filters["end_date"]:
                include = False

        # Tag constraint
        if "since_tag" in filters:
            tag_sha = meta.get("since_tag_sha")
            if tag_sha and meta.get("sha") < tag_sha:
                include = False

        if include:
            filtered.append(doc)

    return filtered

from typing import List, Dict


def select_top_commits(chunks: List[Dict], max_commits: int) -> List[Dict]:
    """
    Select top N unique commits by SHA (preserve order from ranking/sorting)
    """
    seen = set()
    selected = []

    for c in chunks:
        sha = c["metadata"]["sha"]
        if sha not in seen:
            selected.append(c)
            seen.add(sha)
        if len(seen) >= max_commits:
            break

    return selected

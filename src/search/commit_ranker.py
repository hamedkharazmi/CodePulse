from typing import List, Dict
import time
import math


class CommitRanker:
    def __init__(
        self,
        recency_weight: float = 0.3,
        change_weight: float = 0.2,
        file_weight: float = 0.2,
    ):
        self.recency_weight = recency_weight
        self.change_weight = change_weight
        self.file_weight = file_weight

    def rank(self, commits: List[Dict], query: str) -> List[Dict]:
        now = time.time()

        for c in commits:
            score = 0.0
            meta = c.get("metadata", {})

            # Recency
            ts = meta.get("commit_ts")
            if ts:
                age_days = max((now - ts) / 86400, 1)
                score += self.recency_weight * (1 / math.log(age_days + 1))

            # Change size
            changes = (meta.get("additions", 0) or 0) + (meta.get("deletions", 0) or 0)
            score += self.change_weight * math.log(changes + 1)

            # File relevance
            files = meta.get("files_changed", "")
            if isinstance(files, str):
                for token in query.lower().split():
                    if token in files.lower():
                        score += self.file_weight
                        break

            c["_rank_score"] = score

        return sorted(commits, key=lambda x: x["_rank_score"], reverse=True)

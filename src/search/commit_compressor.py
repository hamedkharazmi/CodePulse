from typing import List, Dict
from collections import defaultdict


class CommitCompressor:
    MAX_CHARS = 2000

    def merge_by_sha(self, chunks: List[Dict]) -> List[Dict]:
        grouped = defaultdict(list)

        for c in chunks:
            sha = c["metadata"].get("sha")
            grouped[sha].append(c)

        merged = []
        for sha, items in grouped.items():
            merged.append({
                "sha": sha,
                "metadata": items[0]["metadata"],
                "texts": [i["text"] for i in items],
            })

        return merged

    def compress(self, commits: List[Dict]) -> List[Dict]:
        compressed = []

        for c in commits:
            full_text = "\n".join(c["texts"])

            if len(full_text) > self.MAX_CHARS:
                full_text = (
                    full_text[: self.MAX_CHARS]
                    + "\n...[diff truncated for length]"
                )

            compressed.append({
                "sha": c["sha"],
                "metadata": c["metadata"],
                "summary": full_text,
            })

        return compressed

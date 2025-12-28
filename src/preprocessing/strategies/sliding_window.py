from ..base import ChunkingStrategy
from typing import List


class SlidingWindowChunker(ChunkingStrategy):
    def __init__(self, size: int, step: int):
        self.size = size
        self.step = step

    def chunk(self, text: str) -> List[str]:
        if self.size <= 0 or self.step <= 0:
            raise ValueError("size and step must be positive")

        chunks = []
        n = len(text)

        for i in range(0, n, self.step):
            chunk = text[i : i + self.size]
            chunks.append(chunk)
            if i + self.size >= n:
                break

        return chunks

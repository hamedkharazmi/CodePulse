import re
from ..base import ChunkingStrategy
from typing import List


class MarkdownSectionChunker(ChunkingStrategy):
    def __init__(self, level: int = 2):
        self.level = level

    def chunk(self, text: str) -> List[str]:
        header_pattern = r'^(#{' + str(self.level) + r'} )(.+)$'
        pattern = re.compile(header_pattern, re.MULTILINE)

        parts = pattern.split(text)
        sections = []

        for i in range(1, len(parts), 3):
            header = (parts[i] + parts[i + 1]).strip()
            content = parts[i + 2].strip() if i + 2 < len(parts) else ""

            sections.append(
                f"{header}\n\n{content}" if content else header
            )

        return sections

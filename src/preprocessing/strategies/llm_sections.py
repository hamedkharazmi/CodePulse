from ..base import ChunkingStrategy
from openai import OpenAI
from typing import List
import textwrap

class LLMSectionChunker(ChunkingStrategy):
    def __init__(self, model: str = "gpt-4o-mini", mode: str = "logical", max_chunk_chars: int = 2000):
        """
        LLM-based commit chunker for long commits.
        
        Args:
            model: OpenAI model to use
            mode: 'logical' → split into multiple commit-related sections
                  'single' → return as one chunk but preprocessed
            max_chunk_chars: maximum number of characters per chunk
        """
        self.client = OpenAI()
        self.model = model
        self.mode = mode
        self.max_chunk_chars = max_chunk_chars

        if mode not in ["logical", "single"]:
            raise ValueError("mode must be 'logical' or 'single'")

    def chunk(self, commit_text: str) -> List[str]:
        """
        Split commit text into chunks suitable for RAG embedding.
        """
        structured_format = (
            "Commit message:\n<commit message>\n\n"
            "Files changed:\n<files changed>\n\n"
            "Diff summary:\n<diff content>"
        )
        if self.mode == "single":
            prompt = textwrap.dedent(f"""
                You are given a Git commit with message, diff summary, and files changed.
                Reformat it into a **single self-contained chunk** that preserves:
                - All filenames and modules changed
                - Important code changes
                - Any comments in the diff

                Use this **strict structure** for output:

                {structured_format}

                Keep total length under {self.max_chunk_chars} characters.
                Do not add any extra text, commentary, or labels.

                <COMMIT>
                {commit_text}
                </COMMIT>
            """).strip()
        else:  # logical mode
            prompt = textwrap.dedent(f"""
                You are given a Git commit with message, diff summary, and files changed.
                This commit may contain multiple logical changes (different files, modules, or features).

                Task:
                1. Split the commit into multiple **logical, self-contained sections**.
                2. Each section should preserve filenames, modules, and important code details.
                3. Each section must use this **strict structure**:

                {structured_format}

                4. Use '---' to separate sections.
                5. Each section must be **at most {self.max_chunk_chars} characters**.
                6. Do not add any extra text, commentary, or labels.

                <COMMIT>
                {commit_text}
                </COMMIT>
            """).strip()

        response = self.client.responses.create(
            model=self.model,
            input=[{"role": "user", "content": prompt}],
        )

        raw = response.output_text
        if self.mode == "single":
            return [raw.strip()] if raw.strip() else []
        else:
            # split by '---' for logical sections
            return [s.strip() for s in raw.split("---") if s.strip()]

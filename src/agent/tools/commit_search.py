from typing import List, Dict, Optional
from src.types.types import TimeScope
from src.search.helpers.time_scope import timescope_to_metadata


class CommitSearchTool:
    def __init__(self, engine):
        self.engine = engine

    def search_commits(
        self,
        query: str,
        k: Optional[int] = None,
        metadata_filter: Optional[Dict[str, str]] = None,
        time_scope: Optional[TimeScope] = None
    ) -> List[Dict]:
        """
        Search git commit history and diffs for relevant changes.

        Parameters (LLM guidance):
        - query: The natural language question from the user.
        - search_k: Suggested number of commits to retrieve.
          * Normally comes from analyze_query output
          * Can be null → engine will apply default
        - metadata_filter: Optional dictionary of constraints (repo, author, sha, filename, date_range)
          * Normally comes from analyze_query output
          * Can be null → no filtering applied

        Rules for LLM:
        - Use this tool when you need commit evidence to answer the question.
        - If search_k, metadata_filter, or time_scope are null, you can still call the tool; the system will use defaults.
        - Always pass all available information from analyze_query if present.
        - Do NOT invent metadata keys or time constraints.
        """

        filters = metadata_filter.copy() if metadata_filter else {}
        filters.update(timescope_to_metadata(time_scope))

        return self.engine.search(
            query=query,
            n_results=k or 5,
            metadata_filter=filters,
        )

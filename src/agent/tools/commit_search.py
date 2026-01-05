from typing import List, Dict, Optional
from src.types.types import TimeScope
from src.search.temporal_filter import timescope_to_metadata


class CommitSearchTool:
    def __init__(self, engine):
        self.engine = engine

    def search_commits(
        self,
        query: str,
        search_k: Optional[int] = None,
        metadata_filter: Optional[Dict[str, str]] = None,
        time_scope: Optional[TimeScope] = None,
        mode: str = "semantic"
    ) -> List[Dict]:
        """
        Search git commit history and diffs for relevant changes.

        Parameters (LLM guidance):
        - query: The natural language question from the user.
        - search_k: Suggested number of commits to retrieve.
          * Normally comes from analyze_query output
          * Can be null → engine will apply maximum value.
        - metadata_filter: Optional dictionary of constraints (author, sha, repo, files_changed, commit_date, additions, deletions, total_changes)
          * Normally comes from analyze_query output
          * Can be null → no filtering applied
        - mode: "semantic" or "time"

        Rules for LLM:
        - Use this tool when you need commit evidence to answer the question.
        - If search_k, metadata_filter, or time_scope are null, you can still call the tool; the system will use defaults.
        - Always pass all available information from analyze_query if present.
        - Do NOT invent metadata keys or time constraints.
        """

        filters = metadata_filter.copy() if metadata_filter else {}
        filters.update(timescope_to_metadata(time_scope))

        if time_scope or search_k:
            mode = "time"
        else:
            mode = "semantic"

        print(f'Used {mode}')

        return self.engine.search(
            query=query,
            n_results=search_k,
            metadata_filter=filters,
            mode=mode
        )

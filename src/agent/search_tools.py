from typing import List, Dict, Optional
from pydantic_ai import Agent


class CommitSearch:
    def __init__(self, engine):
        self.engine = engine

    def search(
        self,
        query: str,
        k: int = 5,
        metadata_filter: Optional[Dict[str, str]] = None,
    ) -> List[Dict]:
        """
        Search commit history and diffs for relevant changes.

        Args:
            query (str): Natural language query about code changes.
            k (int): Number of results to return.
            metadata_filter (dict, optional): Metadata constraints such as:
                - repo
                - author
                - sha
                - filename
                - date range (if supported)

        Returns:
            List[Dict]: Matching commit chunks with text and metadata.
        """
        return self.engine.search(
            query=query,
            n_results=k,
            metadata_filter=metadata_filter,
        )

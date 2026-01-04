from src.types.types import QueryAnalysis


def analyze_query(question: str) -> QueryAnalysis:
    """
    Analyze the user's question to extract intent, time scope,
    metadata filters, and suggested search size.

    Rules for LLM:
    - metadata_filters:
      * Only use explicitly mentioned keys
      * Allowed keys: author, sha, commit_date, files_changed, additions, deletions, total_changes, repo
      * Do not invent keys, return null if missing
    - search_k:
      * Use the number specified by the user if given
      * If not specified, suggest a number based on question type and historical depth.
        (e.g., REGRESSION → larger, INTENT → smaller)
      * If unsure, return null (pipeline will use maximum value)
    """

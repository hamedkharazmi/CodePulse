from src.types.types import QueryAnalysis


def analyze_query(question: str) -> QueryAnalysis:
    """
    Analyze the user's question to extract intent, time scope,
    metadata filters, and suggested search size.

    Rules for LLM:
    - metadata_filters:
      * Only use explicitly mentioned keys
      * Allowed keys: repo, author, sha, filename, date_range
      * Do not invent keys, return null if missing
    - search_k:
      * Use the number specified by the user if given
      * If not specified, suggest a number based on question type
        (e.g., REGRESSION → larger, INTENT → smaller)
      * Clamp suggestions between 1 and 50
      * If unsure, return null (pipeline will use default)
    - Use this tool only when intent or time scope is unclear
    """

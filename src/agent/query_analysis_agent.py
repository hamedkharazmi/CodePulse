from typing import Optional, Dict, Literal
from pydantic import BaseModel, Field
from pydantic_ai import Agent


QuestionType = Literal[
    "INTENT",
    "REGRESSION",
    "EVOLUTION",
    "OWNERSHIP",
    "GENERAL",
]

TimeScopeType = Literal[
    "COMMITS",
    "DATE_RANGE",
    "TAG",
]


class TimeScope(BaseModel):
    type: TimeScopeType = Field(
        description="Specifies the kind of time constraint detected in the question. "
                    "Allowed values: COMMITS, DATE_RANGE, TAG"
    )
    value: str = Field(
        description="The raw value corresponding to the time scope. Examples:\n"
                    "- COMMITS: 'last 20 commits'\n"
                    "- DATE_RANGE: '2024-01-01_to_2024-03-31'\n"
                    "- TAG: 'v1.2.0'"
    )

class QueryAnalysis(BaseModel):
    question_type: QuestionType = Field(
        description="High-level intent of the user question."
                    "Allowed values: INTENT, REGRESSION, EVOLUTION, OWNERSHIP, GENERAL"
    )

    time_scope: Optional[TimeScope] = Field(
        description="Time constraint inferred from the question. "
                    "Return null if the question does not imply a time constraint."
    )

    metadata_filters: Optional[Dict[str, str]] = Field(
        description="Explicit metadata constraints to use when searching commits. "
                    "Allowed keys: repo, author, sha, filename, date_range. "
                    "Do not invent keys, use null for missing fields."
    )

    search_k: Optional[int] = Field(
        description="Suggested number of commits to retrieve. Return null if not specified."
    )


QUERY_ANALYSIS_SYSTEM_PROMPT = """
You are a Git Query Analysis Agent.

Task:
- Analyze a natural language question about a Git repository
- Produce a structured JSON output strictly matching the QueryAnalysis schema

Rules:

1. question_type (choose ONE):
    - INTENT      → Why a change was made
    - REGRESSION  → Bugs, breakage, or behavior changes
    - EVOLUTION   → How code has changed over time
    - OWNERSHIP   → Authors or responsibility
    - GENERAL     → Factual summary of changes

2. time_scope (use ONLY if clearly implied):
    - COMMITS     → Recent commits
    - DATE_RANGE  → Specific date range
    - TAG         → Version or release tag
    - If no time is implied, return null

3. metadata_filters:
    - Only use explicitly mentioned constraints
    - Allowed keys: repo, author, sha, filename, date_range
    - Do not invent keys

4. search_k:
    - Suggested number of commits to retrieve based on question type
    - Return null if not specified

Output:
- Return ONLY valid JSON matching the QueryAnalysis schema
- Do NOT include explanations or extra text
"""


def init_query_analysis_agent() -> Agent:
    return Agent(
        name="query_analysis_agent",
        instructions=QUERY_ANALYSIS_SYSTEM_PROMPT,
        output_type=QueryAnalysis,
        model="gpt-4o-mini",
    )

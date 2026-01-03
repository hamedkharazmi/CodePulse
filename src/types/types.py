from typing import Optional, Dict, Literal
from pydantic import BaseModel, Field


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
        description="Type of time constraint: COMMITS, DATE_RANGE, or TAG."
    )
    value: str = Field(
        description="Raw time expression (e.g. 'last 20 commits', 'v1.2.0')."
    )


class QueryAnalysis(BaseModel):
    question_type: QuestionType
    time_scope: Optional[TimeScope]
    metadata_filters: Optional[Dict[str, str]]
    search_k: Optional[int]

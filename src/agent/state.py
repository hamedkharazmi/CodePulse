from dataclasses import dataclass
from typing import Optional, List, Dict
from src.types.types import QueryAnalysis


@dataclass
class ConversationState:
    last_analysis: Optional[QueryAnalysis] = None
    last_commits: Optional[List[Dict]] = None

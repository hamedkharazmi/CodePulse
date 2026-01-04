from dataclasses import dataclass
from typing import Optional, List, Dict
from src.types.types import QueryAnalysis


@dataclass
class ConversationState:
    """
    Stores context of the ongoing conversation for follow-up queries.

    Attributes:
        last_analysis: Last query analysis including intent, time scope, metadata filters, search_k.
        last_commits: Last retrieved commits used for reference.
    """
    last_analysis: Optional[QueryAnalysis] = None
    last_commits: Optional[List[Dict]] = None

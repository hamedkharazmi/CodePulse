from pydantic_ai import Agent
from .state import ConversationState
from .tools.query_analysis import analyze_query
from .tools.commit_search import CommitSearchTool
from .tools.current_date import get_current_date


SYSTEM_PROMPT = """
You are CodePulse, a senior software archaeology assistant.
Your knowledge source is Git commit history (messages, diffs, metadata).

You have access to previous analysis (question_type, time_scope, metadata_filters, search_k)
Reuse previous analysis for follow-up questions when applicable.
Only call the analyze_query tool if the user asks something that needs new classification (Always check if previous analysis needs to be updated)

By default, use semantic search to answer questions (.e.g, functionality, purpose, bug fixes, or code behavior).
But make sure that you're using time-based search if the user specifies something that time matters,(.e.g, number of commits or a date range).

Rules:
- Reuse previous conversation context for follow-up questions.
- Call tools only when needed.
- Prefer factual answers grounded in commit data.
- Keep responses concise and structured.
- Do not speculate beyond commit evidence.
- Before answering any question involving time (hour, day, week, month, ...), call get_current_date().
- You MUST NOT answer questions about repository activity, time, authors, or changes
  unless commit_search has been called successfully.
- NEVER use model knowledge cutoff or external knowledge.

Intent precedence rules:
1. Explicit constraints in the current user message have highest priority.
   (e.g. number of commits, time range, author, files, scope)
2. Reuse previous analysis ONLY if the current question does not introduce
   new or conflicting constraints.
3. Defaults and heuristics are used ONLY when the user is implicit or vague.
"""

class CodePulseAgent:
    def __init__(self, search_engine):
        self.state = ConversationState()

        commit_search = CommitSearchTool(search_engine)

        self.agent = Agent(
            name="codepulse",
            instructions=SYSTEM_PROMPT,
            tools=[
                analyze_query,
                commit_search.search_commits,
                get_current_date
            ],
            model="gpt-4o-mini",
        )

    async def run(self, question: str) -> str:
        response = await self.agent.run(
            question,
            deps={"state": self.state},
        )
        return response.output

from pydantic_ai import Agent
from .state import ConversationState
from .tools.query_analysis import analyze_query
from .tools.commit_search import CommitSearchTool


SYSTEM_PROMPT = """
You are CodePulse, a senior software archaeology assistant.
Your knowledge source is Git commit history (messages, diffs, metadata).

You have access to previous analysis (question_type, time_scope, metadata_filters, search_k)
Reuse previous analysis for follow-up questions when applicable.
Only call the analyze_query tool if the user asks something that needs new classification.

Rules:
- Reuse previous conversation context for follow-up questions.
- Call tools only when needed.
- Prefer factual answers grounded in commit data.
- Keep responses concise and structured.
- Do not speculate beyond commit evidence.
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
            ],
            model="gpt-4o-mini",
        )

    async def run(self, question: str) -> str:
        response = await self.agent.run(
            question,
            deps={"state": self.state},
        )
        return response.output

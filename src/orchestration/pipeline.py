from typing import Optional, Dict
from src.agent.query_analysis_agent import init_query_analysis_agent
from src.agent.search_agent import init_search_agent
from src.search.search_engine import SearchEngine


class CodePulsePipeline:
    def __init__(self, search_engine: SearchEngine):
        # Agents
        self.query_analysis_agent = init_query_analysis_agent()
        self.search_agent = init_search_agent(search_engine)
        # self.search_engine = search_engine

        # Defaults
        self.default_search_k = 5
        self.default_time_scope = {"type": "COMMITS", "value": "last 20 commits"}

    async def run(self, user_question: str) -> Dict:
        # 1. Analyze question
        analysis_result = await self.query_analysis_agent.run(user_question)
        analysis = analysis_result.output

        # 2. Prepare search constraints
        metadata_filter: Dict[str, str] = {}
        if analysis.metadata_filters:
            # Only include non-null values
            metadata_filter = {k: v for k, v in analysis.metadata_filters.items() if v}

        # 3. Determine search_k
        search_k = analysis.search_k or self.default_search_k

        # 4. Determine time_scope
        time_scope = analysis.time_scope.dict() if analysis.time_scope else self.default_time_scope

        # 5. Build enriched question for the agent
        enriched_question = f"""
        User question: {user_question}

        Intent: {analysis.question_type}
        Time scope: {time_scope}
        Metadata filters: {metadata_filter}
        """

        # 6. Run commit analysis agent
        search_result = await self.search_agent.run(
            enriched_question,
            deps={"k": search_k, "metadata_filter": metadata_filter}
        )

        # 7. Return output
        return search_result.output

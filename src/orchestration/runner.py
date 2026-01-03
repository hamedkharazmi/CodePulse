class CodePulseRunner:
    def __init__(self, agent):
        self.agent = agent

    async def run(self, question: str):
        return await self.agent.run(question)

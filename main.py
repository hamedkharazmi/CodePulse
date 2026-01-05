# import os
# import asyncio
# from dotenv import load_dotenv

# from src.ingestion.github_repo import ingest_repository, ingest_local_repo
# from src.preprocessing.pipeline import prepare_commit_chunks
# from src.search.search_engine import SearchEngine
# # from src.agent.search_agent import init_search_agent
# from src.logs.logger import log_interaction_to_file
# # from src.orchestration.pipeline import CodePulsePipeline


# # OWNER = "hamedkharazmi"
# # REPO = "Impact-Scope"
# # GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")


# def initialize_engine():
#     print("Initializing Search Engine...")
#     engine = SearchEngine()
#     print("Search Engine initialized successfully!")
#     return engine


# def initialize_agent(engine):
#     print("Initializing search agent...")
#     agent = init_search_agent(engine)
#     print("Agent initialized successfully!")
#     return agent


# async def main():
#     load_dotenv()
#     # engine = initialize_engine()
#     # agent = CodePulsePipeline(engine)
#     # print("\nReady to answer your questions!")
#     # print("Type 'stop' to exit the program.\n")

#     # while True:
#     #     question = input("Your question: ")
#     #     if question.strip().lower() == 'stop':
#     #         print("Goodbye!")
#     #         break

#     #     print("Processing your question...")
#     #     response = await agent.run(question)
#     #     # log_interaction_to_file(agent, response)
#     #     print("\nResponse:\n", response)
#     #     print("\n" + "="*50 + "\n")



#     # OWNER = "hamedkharazmi"
#     # REPO = "Impact-Scope"
#     # GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

#     # docs = ingest_repository(
#     #     owner=OWNER,
#     #     repo=REPO,
#     #     days=14,
#     #     token=GITHUB_TOKEN
#     # )

#     print('Ingesting local repository...')
#     docs = ingest_local_repo("C:\\Users\\Hamed\\Desktop\\smart-test-analyzer\\impactscope")
#     print(f'Ingested {len(docs)} documents from the repository.')

#     chunks = prepare_commit_chunks(docs, use_llm=True)
#     print(f'Prepared {len(chunks)} chunks from the documents.')

#     engine = SearchEngine()
#     engine.add_chunks(chunks)
#     print('Chunks added to the search engine.')

#     query = "impact analysis roadmap"
#     results = engine.search(
#         query=query,
#         # n_results=5,
#         # metadata_filter={"repo": "Impact-Scope"}
#     )
#     print(f"Search results for '{query}':")
#     print(results)


# if __name__ == "__main__":
#     asyncio.run(main())




import asyncio
from dotenv import load_dotenv
from src.search.search_engine import SearchEngine
from src.agent.codepulse_agent import CodePulseAgent
from src.logs.logger import codepulse_logger


async def main():
    load_dotenv()
    engine = SearchEngine()
    agent = CodePulseAgent(engine)

    print("CodePulse Agent initialized. Type 'exit' or 'quit' to end session.")
    print("-" * 50)

    while True:
        q = input("> ")
        if q.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        try:
            # Log the interaction
            with codepulse_logger.log_interaction(agent, q, "cli"):
                answer = await agent.run(q)
                print(answer)
        except Exception as e:
            print(f"Error: {e}")
            codepulse_logger.log_error(agent, str(e))

        print("-" * 50)


if __name__ == "__main__":
    asyncio.run(main())

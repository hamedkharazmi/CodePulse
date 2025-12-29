import os
import asyncio
from dotenv import load_dotenv

from src.ingestion.github_repo import ingest_repository, ingest_local_repo
from src.preprocessing.pipeline import prepare_commit_chunks
from src.search.search_engine import CommitSearchEngine
from src.agent.search_agent import init_agent
from src.logs.logger import log_interaction_to_file


# OWNER = "hamedkharazmi"
# REPO = "Impact-Scope"
# GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")


def initialize_engine():
    print("Initializing Search Engine...")
    engine = CommitSearchEngine()
    print("Search Engine initialized successfully!")
    return engine


def initialize_agent(engine):
    print("Initializing search agent...")
    agent = init_agent(engine)
    print("Agent initialized successfully!")
    return agent


def main():
    load_dotenv()
    engine = initialize_engine()
    agent = initialize_agent(engine)
    print("\nReady to answer your questions!")
    print("Type 'stop' to exit the program.\n")

    while True:
        question = input("Your question: ")
        if question.strip().lower() == 'stop':
            print("Goodbye!")
            break

        print("Processing your question...")
        response = asyncio.run(agent.run(user_prompt=question))
        log_interaction_to_file(agent, response.new_messages())

        print("\nResponse:\n", response.output)
        print("\n" + "="*50 + "\n")

    # OWNER = "hamedkharazmi"
    # REPO = "Impact-Scope"
    # GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

    # docs = ingest_repository(
    #     owner=OWNER,
    #     repo=REPO,
    #     days=14,
    #     token=GITHUB_TOKEN
    # )

    # docs = ingest_local_repo("C:\\Users\\Hamed\\Desktop\\smart-test-analyzer\\impactscope")

    # engine = CommitSearchEngine()
    # # engine.add_chunks(all_chunks)

    # query = "impact analysis roadmap"
    # results = engine.search(
    #     query=query,
    #     n_results=5,
    #     # metadata_filter={"repo": "Impact-Scope"}
    # )
    # print(f"Search results for '{query}':")
    # print(results)


if __name__ == "__main__":
    main()
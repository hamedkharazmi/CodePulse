import os
from dotenv import load_dotenv

from src.ingestion.github_repo import ingest_repository, ingest_local_repo
from src.preprocessing.pipeline import prepare_commit_chunks
from src.search.search_engine import CommitSearchEngine

if __name__ == "__main__":
    load_dotenv()

    # OWNER = "hamedkharazmi"
    # REPO = "Impact-Scope"
    # GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

    # docs = ingest_repository(
    #     owner=OWNER,
    #     repo=REPO,
    #     days=14,
    #     token=GITHUB_TOKEN
    # )

    # print(f"Ingested {len(docs)} commit documents")
    # print(docs[0])

    docs = ingest_local_repo("C:\\Users\\Hamed\\Desktop\\smart-test-analyzer\\impactscope")
    print(f"Ingested {len(docs)} commit documents")
    print(docs[0])

    all_chunks = prepare_commit_chunks(docs, use_llm=True)
    print(f"Generated {len(all_chunks)} chunks")
    print(all_chunks[0])

    engine = CommitSearchEngine(persist_directory="./chroma_db")
    engine.add_chunks(all_chunks)

    query = "impact analysis roadmap"
    results = engine.search(
        query=query,
        n_results=5,
        # metadata_filter={"repo": "Impact-Scope"}
    )
    print(f"Search results for '{query}':")
    print(results)


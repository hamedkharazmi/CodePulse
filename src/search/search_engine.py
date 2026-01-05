import chromadb
import hashlib
import json
from typing import List, Dict, Optional
from sentence_transformers import SentenceTransformer

from .commit_ranker import CommitRanker
from .commit_compressor import CommitCompressor
from .commit_selector import select_top_commits


class SearchEngine:
    def __init__(
        self,
        embedding_model_name: str = "multi-qa-distilbert-cos-v1",
        collection_name: str = "commit_chunks",
        persist_directory: str = "./chroma_db",
    ):
        self.embedding_model = SentenceTransformer(embedding_model_name)
        self.client = chromadb.PersistentClient(path=persist_directory)

        existing = [c.name for c in self.client.list_collections()]
        if collection_name in existing:
            self.collection = self.client.get_collection(collection_name)
        else:
            self.collection = self.client.create_collection(collection_name)

        self.ranker = CommitRanker()
        self.compressor = CommitCompressor()

    def _embed_texts(self, texts: List[str]) -> List[List[float]]:
        return self.embedding_model.encode(texts).tolist()

    def _make_chunk_id(self, chunk: Dict, index: int) -> str:
        sha = chunk.get("metadata", {}).get("sha", "no_sha")
        text_hash = hashlib.sha1(chunk["text"].encode("utf-8")).hexdigest()[:12]
        return f"{sha}_{text_hash}_{index}"

    def _normalize_metadata(self, metadata: Dict) -> Dict:
        clean = {}
        for k, v in metadata.items():
            if isinstance(v, (str, int, float, bool)) or v is None:
                clean[k] = v
            elif isinstance(v, list):
                clean[k] = ", ".join(map(str, v))
            elif isinstance(v, dict):
                clean[k] = json.dumps(v)
            else:
                clean[k] = str(v)
        return clean

    def add_chunks(self, chunks: List[Dict]):
        texts, metadatas, ids = [], [], []

        for i, chunk in enumerate(chunks):
            texts.append(chunk["text"])
            metadatas.append(self._normalize_metadata(chunk.get("metadata", {})))
            ids.append(self._make_chunk_id(chunk, i))

        embeddings = self._embed_texts(texts)

        self.collection.add(
            documents=texts,
            metadatas=metadatas,
            ids=ids,
            embeddings=embeddings,
        )

    def search(
        self,
        query: str,
        n_results: Optional[int] = None,
        metadata_filter: Optional[Dict] = None,
        mode: str = "semantic",  # "semantic" or "time"
    ) -> List[Dict]:
        """
        Full search with optional semantic or time-based ranking.

        Parameters:
        - query: user question or search string
        - n_results: number of commits/chunks to return (after ranking and selection)
        - metadata_filter: dict of metadata constraints (any key)
        - mode: "semantic" → use embeddings + ranker
                "time" → sort by commit_ts

        Steps (semantic):
        1. DB query (filtered)
        2. Rank chunks (semantic relevance)
        3. Select top-N chunks
        4. Merge by SHA
        5. Compress diffs

        Steps (time):
        1. DB query (filtered)
        2. Sort by commit_ts descending
        3. Select top-N chunks
        4. Merge by SHA
        5. Compress diffs
        """
        fetch_k = (n_results * 5) if n_results else 1000

        # -----------------------------
        # Semantic search branch
        # -----------------------------
        if mode == "semantic":
            query_embedding = self._embed_texts([query])[0]

            raw = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=fetch_k,
                where=metadata_filter or None,
            )

            docs = [
                {"text": t, "metadata": m}
                for t, m in zip(raw["documents"][0], raw["metadatas"][0])
            ]

            if not docs:
                return []

            ranked = self.ranker.rank(docs, query)

        # -----------------------------
        # Time-based search branch
        # -----------------------------
        else:  # mode == "time"
            raw = self.collection.get(
                where=metadata_filter or None,
                limit=fetch_k,
            )

            docs = [
                {"text": t, "metadata": m}
                for t, m in zip(raw["documents"], raw["metadatas"])
            ]

            if not docs:
                return []

            ranked = sorted(
                docs,
                key=lambda c: c["metadata"].get("commit_ts", 0),
                reverse=True,
            )

        # -----------------------------
        # Post-processing (shared)
        # -----------------------------
        top_chunks = (
            select_top_commits(ranked, n_results)
            if n_results else ranked
        )

        merged = self.compressor.merge_by_sha(top_chunks)
        compressed = self.compressor.compress(merged)

        return compressed
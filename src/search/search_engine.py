import chromadb
import hashlib
import json
from typing import List, Dict, Optional
from sentence_transformers import SentenceTransformer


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
        n_results: int = 5,
        metadata_filter: Optional[Dict] = None,
    ) -> List[Dict]:
        """
        Full DB-level filtering.
        metadata_filter: can contain ANY metadata keys
        Example:
            {"author": "alice", "commit_ts": {"$gte": 1704067200, "$lte": 1704326400}}
        """
        query_embedding = self._embed_texts([query])[0]

        raw = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=(n_results * 5) if n_results is not None else 1000,  # fetch more for internal ranking
            where=metadata_filter or None,
        )

        docs = [
            {"text": t, "metadata": m}
            for t, m in zip(raw["documents"][0], raw["metadatas"][0])
        ]

        return docs[:n_results] if n_results is not None else docs

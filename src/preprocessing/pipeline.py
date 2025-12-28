from typing import List, Dict
from .strategies import SlidingWindowChunker, LLMSectionChunker

# Sliding window fallback for very long commits
SLIDING_SIZE = 1000
SLIDING_STEP = 500
LONG_COMMIT_THRESHOLD = 2000  # chars
MULTI_FILE_THRESHOLD = 1  # commits touching >1 file are “complex”

def prepare_commit_chunks(
    commit_docs: List[Dict],
    use_llm: bool = False,
    max_commit_length: int = LONG_COMMIT_THRESHOLD,
    max_chunk_chars: int = 2000
) -> List[Dict]:
    """
    Prepare RAG-ready chunks from commits using file-aware logic and optional LLM chunking.

    Args:
        commit_docs: list of commit documents
        use_llm: whether to use LLM for complex commits
        max_commit_length: char threshold to trigger chunking
        max_chunk_chars: max chars per LLM chunk

    Returns:
        List of dicts: {'text': ..., 'metadata': ...}
    """
    chunks = []
    sliding_chunker = SlidingWindowChunker(size=SLIDING_SIZE, step=SLIDING_STEP)
    llm_chunker = LLMSectionChunker(mode="logical", max_chunk_chars=max_chunk_chars) if use_llm else None

    for doc in commit_docs:
        text = doc["text"]
        metadata = doc["metadata"]
        files_changed = metadata.get("files_changed", [])

        # Determine if commit is "complex"
        is_complex = len(text) > max_commit_length or len(files_changed) > MULTI_FILE_THRESHOLD

        if not is_complex:
            # simple commit → keep as single chunk
            chunks.append({"text": text, "metadata": metadata})
        else:
            # complex commit
            if llm_chunker:
                logical_chunks = llm_chunker.chunk(text)
                for c in logical_chunks:
                    chunks.append({"text": c, "metadata": metadata})
            else:
                window_chunks = sliding_chunker.chunk(text)
                for c in window_chunks:
                    chunks.append({"text": c, "metadata": metadata})

    return chunks

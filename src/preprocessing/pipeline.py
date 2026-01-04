from typing import List, Dict
from .strategies import SlidingWindowChunker, LLMSectionChunker


SLIDING_SIZE = 1000
SLIDING_STEP = 500
LONG_COMMIT_THRESHOLD = 2000
MULTI_FILE_THRESHOLD = 1

def prepare_commit_chunks(
    commit_docs: List[Dict],
    use_llm: bool = False,
    max_commit_length: int = LONG_COMMIT_THRESHOLD,
    max_chunk_chars: int = 2000
) -> List[Dict]:
    chunks = []
    sliding_chunker = SlidingWindowChunker(size=SLIDING_SIZE, step=SLIDING_STEP)
    llm_chunker = LLMSectionChunker(mode="logical", max_chunk_chars=max_chunk_chars) if use_llm else None

    for doc in commit_docs:
        text = doc["text"]
        metadata = doc["metadata"]
        files_changed = metadata.get("files_changed", [])

        is_complex = len(text) > max_commit_length or len(files_changed) > MULTI_FILE_THRESHOLD

        if not is_complex:
            chunks.append({"text": text, "metadata": metadata})
        else:
            if llm_chunker:
                for c in llm_chunker.chunk(text):
                    chunks.append({"text": c, "metadata": metadata})
            else:
                for c in sliding_chunker.chunk(text):
                    chunks.append({"text": c, "metadata": metadata})

    return chunks

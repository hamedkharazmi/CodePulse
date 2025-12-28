from abc import ABC, abstractmethod
from typing import List, Dict, Any


class ChunkingStrategy(ABC):
    """
    Defines how a document's content is split into chunks.
    """

    @abstractmethod
    def chunk(self, text: str) -> List[Any]:
        """
        Split raw text into chunks.
        """
        pass

    def build_documents(
        self,
        docs: List[Dict[str, Any]],
        content_key: str = "content",
        output_key: str = "section",
    ) -> List[Dict[str, Any]]:
        """
        Shared preprocessing loop for all strategies.
        """
        output = []

        for doc in docs:
            doc_copy = doc.copy()
            content = doc_copy.pop(content_key)

            chunks = self.chunk(content)
            for chunk in chunks:
                new_doc = doc_copy.copy()
                new_doc[output_key] = chunk
                output.append(new_doc)

        return output

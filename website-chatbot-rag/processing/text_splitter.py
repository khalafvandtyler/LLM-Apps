
from config.settings import (
    CHUNK_SIZE,
    CHUNK_OVERLAP
)


class TextSplitter:

    def __init__(
        self,
        chunk_size=CHUNK_SIZE,
        overlap=CHUNK_OVERLAP
    ):

        if chunk_size <= 0:
            raise ValueError("Chunk size must be positive")

        if overlap < 0 or overlap >= chunk_size:
            raise ValueError(
                "Overlap must be non-negative and smaller than chunk size"
            )

        self.chunk_size = chunk_size
        self.overlap = overlap

    def split(self, documents):

        chunks = []

        for document in documents:

            words = document.content.split()

            start = 0

            while start < len(words):

                end = start + self.chunk_size

                chunk_text = " ".join(
                    words[start:end]
                )

                if chunk_text.strip():

                    chunks.append({
                        "text": chunk_text,
                        "source": document.source,
                        "title": document.title
                    })

                start += (
                    self.chunk_size - self.overlap
                )

        return chunks


import json
import numpy as np

from urllib.parse import urlparse

from app.config import settings
from app.utils import (
    write_jsonl,
    read_jsonl,
    make_id,
    normalize_start_url
)


class LocalStorage:

    def __init__(self, domain):

        normalized = normalize_start_url(domain)

        hostname = urlparse(normalized).hostname

        if not hostname:
            raise ValueError("Invalid domain")

        self.domain = hostname.lower()

        # Domain-specific directory
        self.root = (
            settings.DATA_DIR / make_id(self.domain)
        )

        self.asset_dir = self.root / "assets"

        # Create directories
        self.root.mkdir(
            parents=True,
            exist_ok=True
        )

        self.asset_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        # Initialize all storage files
        self.pages_file = self.root / "pages.jsonl"

        self.objects_file = self.root / "objects.jsonl"

        self.relations_file = (
            self.root / "relationships.jsonl"
        )

        self.chunks_file = self.root / "chunks.jsonl"

        self.vectors_file = self.root / "embeddings.npy"

        self.index_file = self.root / "index.json"

    def save(
        self,
        pages,
        objects,
        relationships,
        chunks,
        vectors
    ):

        print("[STORAGE] Saving pages...")

        write_jsonl(
            self.pages_file,
            pages
        )

        print("[STORAGE] Saving objects...")

        write_jsonl(
            self.objects_file,
            objects
        )

        print("[STORAGE] Saving relationships...")

        write_jsonl(
            self.relations_file,
            relationships
        )

        print("[STORAGE] Saving chunks...")

        write_jsonl(
            self.chunks_file,
            chunks
        )

        print("[STORAGE] Saving embeddings...")

        np.save(
            self.vectors_file,
            vectors
        )

        metadata = {

            "domain": self.domain,

            "page_count": len(pages),

            "object_count": len(objects),

            "relationship_count": len(relationships),

            "chunk_count": len(chunks),

            "embedding_dimension": (
                int(vectors.shape[1])
                if vectors.ndim == 2
                else 0
            ),

            "version": 1

        }

        self.index_file.write_text(
            json.dumps(
                metadata,
                indent=2
            ),
            encoding="utf-8"
        )

        print("[STORAGE] All files saved successfully.")

    def load(self):

        if not self.vectors_file.exists():

            raise FileNotFoundError(
                "No vector index found. "
                "Please ingest the domain first."
            )

        chunks = read_jsonl(
            self.chunks_file
        )

        objects = read_jsonl(
            self.objects_file
        )

        relationships = read_jsonl(
            self.relations_file
        )

        vectors = np.load(
            self.vectors_file,
            allow_pickle=False
        )

        if len(chunks) != len(vectors):

            raise ValueError(
                "Chunk and embedding counts do not match."
            )

        if vectors.ndim != 2:

            raise ValueError(
                "Invalid embedding matrix."
            )

        if not np.isfinite(vectors).all():

            raise ValueError(
                "Embedding matrix contains invalid values."
            )

        return {

            "chunks": chunks,

            "objects": objects,

            "relationships": relationships,

            "vectors": vectors

        }

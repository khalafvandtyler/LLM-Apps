
import faiss
import json
import numpy as np

from pathlib import Path


class FAISSStore:

    def __init__(
        self,
        embedding_model,
        index_path,
        metadata_path
    ):

        self.embedding_model = embedding_model

        self.index_path = Path(index_path)
        self.metadata_path = Path(metadata_path)

        self.index = None
        self.metadata = []

    def build(self, chunks):

        if not chunks:
            raise ValueError("No chunks provided")

        texts = [
            chunk["text"]
            for chunk in chunks
        ]

        print("Generating embeddings...")

        embeddings = self.embedding_model.embed_documents(
            texts
        )

        dimension = embeddings.shape[1]

        self.index = faiss.IndexFlatIP(
            dimension
        )

        self.index.add(embeddings)

        self.metadata = chunks

        print(
            f"FAISS database created with {len(chunks)} chunks."
        )

    def search(self, question, top_k=5):

        if self.index is None:
            raise RuntimeError("Vector database not loaded")

        if self.index.ntotal == 0:
            return []

        query_vector = self.embedding_model.embed_query(
            question
        )

        k = min(top_k, self.index.ntotal)

        scores, indices = self.index.search(
            query_vector,
            k
        )

        results = []

        for score, index_id in zip(
            scores[0],
            indices[0]
        ):

            if index_id < 0:
                continue

            item = self.metadata[index_id].copy()

            item["score"] = float(score)

            results.append(item)

        return results

    def save(self):

        if self.index is None:
            raise RuntimeError("No index to save")

        self.index_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        faiss.write_index(
            self.index,
            str(self.index_path)
        )

        with open(
            self.metadata_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                self.metadata,
                file,
                ensure_ascii=False,
                indent=2
            )

        print("Vector database saved.")

    def load(self):

        if not self.index_path.exists():
            raise FileNotFoundError("FAISS index not found")

        if not self.metadata_path.exists():
            raise FileNotFoundError("Metadata not found")

        self.index = faiss.read_index(
            str(self.index_path)
        )

        with open(
            self.metadata_path,
            "r",
            encoding="utf-8"
        ) as file:

            self.metadata = json.load(file)

        if self.index.ntotal != len(self.metadata):
            raise ValueError(
                "Index and metadata sizes do not match"
            )

        print(
            f"Loaded {self.index.ntotal} vectors."
        )

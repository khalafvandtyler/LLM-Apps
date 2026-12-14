
import numpy as np

from sentence_transformers import SentenceTransformer

from app.config import settings


class EmbeddingManager:

    def __init__(self):

        print("[EMBEDDING] Loading model")

        self.model = SentenceTransformer(
            settings.EMBEDDING_MODEL
        )

    def encode(self, texts):

        vectors = self.model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=False
        )

        return np.asarray(
            vectors,
            dtype=np.float32
        )

    def dimension(self):

        return self.model.get_sentence_embedding_dimension()

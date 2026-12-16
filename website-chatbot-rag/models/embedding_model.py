
from sentence_transformers import SentenceTransformer


class EmbeddingModel:

    def __init__(
        self,
        model_name="BAAI/bge-small-en-v1.5"
    ):

        print("Loading embedding model...")

        self.model = SentenceTransformer(
            model_name
        )

        print("Embedding model loaded.")

    def embed_documents(self, texts):

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=True
        )

        return embeddings.astype("float32")

    def embed_query(self, question):

        embedding = self.model.encode(
            [question],
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return embedding.astype("float32")

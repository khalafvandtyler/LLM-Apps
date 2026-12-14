
from collections import defaultdict

from app.embeddings import EmbeddingManager
from app.storage import LocalStorage


class RAGRetriever:

    def __init__(self, domain):

        self.storage = LocalStorage(domain)

        data = self.storage.load()

        self.chunks = data["chunks"]

        self.objects = data["objects"]

        self.relationships = data["relationships"]

        self.vectors = data["vectors"]

        self.embedding_manager = EmbeddingManager()

        self.object_map = {
            obj["id"]: obj
            for obj in self.objects
        }

        self.relationship_map = defaultdict(list)

        for relation in self.relationships:

            source = relation["source_id"]

            target = relation["target_id"]

            self.relationship_map[source].append(
                {
                    "object_id": target,
                    "type": relation["type"]
                }
            )

            self.relationship_map[target].append(
                {
                    "object_id": source,
                    "type": relation["type"]
                }
            )

    def expand_relationships(self, object_id, max_related=10):

        related = []

        seen = set()

        for relation in self.relationship_map.get(
            object_id,
            []
        ):

            related_id = relation["object_id"]

            if related_id in seen:
                continue

            seen.add(related_id)

            obj = self.object_map.get(
                related_id
            )

            if obj:

                related.append({

                    "id": obj["id"],

                    "type": obj["type"],

                    "content": obj.get("content", {}),

                    "relationship": relation["type"]

                })

            if len(related) >= max_related:
                break

        return related

    def retrieve(self, query, top_k=5, expand=True):

        if not self.chunks:
            return []

        query_vector = self.embedding_manager.encode(
            [query]
        )[0]

        scores = self.vectors @ query_vector

        top_indices = scores.argsort()[::-1][:top_k]

        results = []

        for index in top_indices:

            index = int(index)

            chunk = self.chunks[index]

            object_id = chunk["object_id"]

            related = (
                self.expand_relationships(object_id)
                if expand
                else []
            )

            parent_id = chunk.get("parent_id")

            if parent_id:

                parent = self.object_map.get(
                    parent_id
                )

                if parent:

                    related.append({

                        "id": parent["id"],

                        "type": parent["type"],

                        "content": parent.get(
                            "content",
                            {}
                        ),

                        "relationship": "parent_section"

                    })

            results.append({

                "score": float(scores[index]),

                "chunk_id": chunk["id"],

                "object_id": object_id,

                "text": chunk["text"],

                "content_type": chunk["content_type"],

                "source_url": chunk["url"],

                "page_title": chunk["page_title"],

                "asset_path": chunk.get("asset_path"),

                "related_content": related

            })

        return results

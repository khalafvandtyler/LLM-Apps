
from app.crawler import WebsiteCrawler
from app.extractor import ContentExtractor
from app.chunker import SemanticChunker
from app.embeddings import EmbeddingManager
from app.storage import LocalStorage
from app.config import settings


class IngestionPipeline:

    def __init__(self, domain):

        self.domain = domain

        self.crawler = WebsiteCrawler(domain)

        self.storage = LocalStorage(domain)

        self.extractor = ContentExtractor(
            self.storage.asset_dir
        )

        self.chunker = SemanticChunker()

        self.embedding_manager = EmbeddingManager()

    def ingest(self):

        pages = []
        objects = []
        relationships = []
        chunks = []

        print("\nStarting ingestion:", self.domain)

        asset_hosts = (
            self.crawler.allowed_hosts
            | settings.ALLOWED_EXTERNAL_HOSTS
        )

        for raw_page in self.crawler.crawl():

            print("\n[EXTRACT]", raw_page["url"])

            page = self.extractor.extract(
                raw_page["url"],
                raw_page["html"],
                asset_hosts
            )

            print(
                "[EXTRACTED OBJECTS]",
                len(page["objects"])
            )

            pages.append({
                "id": page["id"],
                "url": page["url"],
                "title": page["title"]
            })

            objects.extend(page["objects"])

            relationships.extend(
                page["relationships"]
            )

            page_chunks = self.chunker.create_chunks(
                page
            )

            chunks.extend(page_chunks)

            print(
                "[GENERATED CHUNKS]",
                len(page_chunks)
            )

        print("\n========== CRAWL SUMMARY ==========")

        print("Pages:", len(pages))
        print("Objects:", len(objects))
        print("Relationships:", len(relationships))
        print("Chunks:", len(chunks))

        if not pages:

            print(
                "ERROR: No pages crawled. "
                "Check redirects, robots.txt and HTTP access."
            )

            return {}

        if not chunks:

            print(
                "ERROR: Pages were crawled, "
                "but no indexable content was extracted."
            )

            return {}

        print("\nGenerating embeddings...")

        vectors = self.embedding_manager.encode([
            chunk["text"]
            for chunk in chunks
        ])

        self.storage.save(
            pages,
            objects,
            relationships,
            chunks,
            vectors
        )

        result = {
            "domain": self.domain,
            "pages": len(pages),
            "objects": len(objects),
            "relationships": len(relationships),
            "chunks": len(chunks),
            "embedding_shape": list(vectors.shape)
        }

        print("\nINGESTION COMPLETE")
        print(result)

        return result

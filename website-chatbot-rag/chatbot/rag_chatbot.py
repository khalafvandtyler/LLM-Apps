
from crawler.website_crawler import WebsiteCrawler

from processing.text_splitter import TextSplitter

from models.embedding_model import EmbeddingModel

from models.llm_model import LLMModel

from vectorstore.faiss_store import FAISSStore

from config.settings import (
    FAISS_INDEX_PATH,
    METADATA_PATH,
    TOP_K,
    EMBEDDING_MODEL
)


class RAGChatbot:

    def __init__(self):

        print("Initializing chatbot...")

        self.crawler = WebsiteCrawler()

        self.splitter = TextSplitter()

        self.embedding_model = EmbeddingModel(
            EMBEDDING_MODEL
        )

        self.llm = LLMModel()

        self.vector_store = FAISSStore(
            embedding_model=self.embedding_model,
            index_path=FAISS_INDEX_PATH,
            metadata_path=METADATA_PATH
        )

        self.history = []

        print("Chatbot initialized.")

    # ======================================
    # INDEX WEBSITE
    # ======================================

    def index_website(self, website_url):

        print("Starting website indexing...")

        documents = self.crawler.crawl(
            website_url
        )

        if not documents:
            raise ValueError(
                "No content extracted from website"
            )

        chunks = self.splitter.split(
            documents
        )

        if not chunks:
            raise ValueError(
                "No text chunks created"
            )

        self.vector_store.build(chunks)

        self.vector_store.save()

        self.history = []

        return {
            "pages": len(documents),
            "chunks": len(chunks)
        }

    # ======================================
    # LOAD EXISTING KNOWLEDGE BASE
    # ======================================

    def load_knowledge_base(self):

        self.vector_store.load()

    # ======================================
    # RETRIEVE CONTEXT
    # ======================================

    def retrieve(self, question):

        return self.vector_store.search(
            question,
            top_k=TOP_K
        )

    # ======================================
    # GENERATE ANSWER
    # ======================================

    def ask(self, question):

        if self.vector_store.index is None:
            raise RuntimeError(
                "Please index a website first"
            )

        results = self.retrieve(question)

        if not results:
            return {
                "answer": "No relevant website information was found.",
                "sources": []
            }

        context_parts = []

        sources = []

        for item in results:

            context_parts.append(
                f"""
Source URL: {item['source']}

Page title: {item['title']}

Website content:
{item['text']}
"""
            )

            if item["source"] not in sources:
                sources.append(item["source"])

        context = "\n\n".join(
            context_parts
        )

        answer = self.llm.generate(
            question=question,
            context=context,
            history=self.history
        )

        # Maintain conversational memory
        self.history.append({
            "role": "user",
            "content": question
        })

        self.history.append({
            "role": "assistant",
            "content": answer
        })

        # Keep history bounded
        self.history = self.history[-10:]

        return {
            "answer": answer,
            "sources": sources
        }

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


class Settings:

    VISION_MODEL = os.getenv(
        "VISION_MODEL",
        "openai/qwen2.5vl:7b"
    )

    VISION_API_BASE = os.getenv(
        "VISION_API_BASE",
        "http://localhost:11434/v1"
    )

    VISION_API_KEY = os.getenv(
        "VISION_API_KEY",
        "ollama"
    )

    EMBEDDING_MODEL = os.getenv(
        "EMBEDDING_MODEL",
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    MAX_PAGES = int(os.getenv("MAX_PAGES", "100"))

    CRAWL_DELAY = float(os.getenv("CRAWL_DELAY", "1"))

    REQUEST_TIMEOUT = int(
        os.getenv("REQUEST_TIMEOUT", "25")
    )

    MAX_IMAGE_SIZE_MB = int(
        os.getenv("MAX_IMAGE_SIZE_MB", "15")
    )

    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "700"))

    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "100"))

    DATA_DIR = Path(os.getenv("DATA_DIR", "rag_data"))

    ASSET_DIR = DATA_DIR / "assets"

    ENABLE_VISION = (
        os.getenv("ENABLE_VISION", "true").lower() == "true"
    )

    ENABLE_JS_RENDERING = (
        os.getenv("ENABLE_JS_RENDERING", "false").lower() == "true"
    )

    ALLOWED_EXTERNAL_HOSTS = {
        host.strip().lower()
        for host in os.getenv(
            "ALLOWED_EXTERNAL_HOSTS", ""
        ).split(",")
        if host.strip()
    }


settings = Settings()

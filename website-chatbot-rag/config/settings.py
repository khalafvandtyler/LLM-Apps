
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Project root
BASE_DIR = Path(__file__).resolve().parent.parent

# Storage directories
DATA_DIR = BASE_DIR / "data"
STORAGE_DIR = BASE_DIR / "storage"

DATA_DIR.mkdir(exist_ok=True)
STORAGE_DIR.mkdir(exist_ok=True)

# Ollama configuration
OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434"
)

LLM_MODEL = os.getenv(
    "LLM_MODEL",
    "llama3.1:8b"
)

# Embedding configuration
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "BAAI/bge-small-en-v1.5"
)

# Crawler configuration
MAX_PAGES = int(os.getenv("MAX_PAGES", "30"))
REQUEST_TIMEOUT = 15
REQUEST_DELAY = 1.0

# Text splitting configuration
CHUNK_SIZE = 200
CHUNK_OVERLAP = 40

# Retrieval configuration
TOP_K = 5

# Persistent storage
FAISS_INDEX_PATH = STORAGE_DIR / "website.index"
METADATA_PATH = STORAGE_DIR / "metadata.json"

# LiteLLM for OpenAI-compatible vision model integration.

# Ollama + Qwen2.5-VL for local image and diagram descriptions.

# Trafilatura + BeautifulSoup for website content extraction.

# Playwright for optional JavaScript-rendered websites.

# Sentence Transformers for text embeddings.

# NumPy for local vector similarity search.

# JSONL + local files for persistence.

# FastAPI for the RAG retrieval endpoint.

python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows
# .venv\Scripts\activate

pip install -r requirements.txt

playwright install chromium

# Install Ollama and download the vision model:

ollama pull qwen2.5vl:7b

# Start the Ollama service:

ollama serve

python3 main.py ingest --domain python.org

# Query the indexed content

python3 main.py query \
    --domain python.org \
    --text "Explain the Python architecture" \
    --top-k 5

# Start the API
python3 main.py serve

# FastAPI interactive documentation

http://localhost:8000/docs?utm_source=chatgpt.com

# Example API request:
{
  "domain": "python.org",
  "query": "What do the diagrams explain?",
  "top_k": 5,
  "expand_relationships": true
}

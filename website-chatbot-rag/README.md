# AI chatbot for any website (Website AI assistant)

Ask questions about any supported website using open-source language models

## Instructions to run the project:

python3 -m venv .venv

### Linux / macOS:
source .venv/bin/activate

### Windows:
.venv\Scripts\activate

pip install -r requirements.txt

### Install Ollama and download the following model:

ollama pull llama3.1:8b

### Start the Ollama service:

ollama serve

### Start Streamlit

streamlit run app.py

### Open:

http://localhost:8501 

### Test the chatbot

Enter https://example.com (your website)

Click Index Website.

Wait for crawling and embedding generation.

Ask questions about the website.
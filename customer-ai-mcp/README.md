# Customer Search Assistant Using MCP

An AI-powered customer search application built with Python and Model Context Protocol (MCP), enabling users to retrieve customer information through natural language queries using open-source LLMs.

## Instructions to run the project:

python3 -m venv .venv

### Linux / macOS:
source .venv/bin/activate

### Windows:
.venv\Scripts\activate

pip install -r requirements.txt

### Install Ollama and download the following model:

ollama pull qwen2.5:3b

### Start the Ollama service:

ollama serve

### Run the application:

python3 client.py

### Test the application:

Here are some example conversations:

Find customer C10002

Find the customer who has an outstanding balance of $95,000.

Show me all available customers
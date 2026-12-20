# Customer Agent Using LangChain

A small local AI agent built with LangChain, Ollama, and Qwen 3. It searches customer profiles and retrieves order/payment history from JSON files.

## Features

- Search customers by name, email, city, or segment
- Retrieve a customer profile
- Retrieve customer orders
- Retrieve customer payments
- Summarize order activity

## Project structure

```text
simple-langchain-customer-agent/
├── agent.py
├── tools.py
├── requirements.txt
└── data/
    ├── customers.json
    ├── orders.json
    └── payments.json
```

The sample dataset contains 20 customer profiles, their orders, and related payment records. All names, email addresses, phone numbers, and transactions are fictional demonstration data.

## Requirements

- Python 3.10+
- Ollama
- Qwen 3 model

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
ollama pull qwen3
```

Make sure Ollama is running, then start the agent:

```bash
ollama serve
```

```bash
python3 agent.py
```

## Example questions

- Find customers in Vancouver.
- Search for Sarah.
- Show customer 1002's profile.
- Show all orders for customer 1005.
- What payments has customer 1003 made?
- Summarize customer 1008's activity.
- Find loyal customers and summarize their order history.

## How it works

1. The user asks a question.
2. The LLM decides which customer-data tool is appropriate.
3. LangChain executes the selected Python tool.
4. The tool reads the relevant JSON file and returns matching records.
5. The LLM uses the tool result to formulate an answer.

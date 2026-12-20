# Customer Intelligence Multi-Agent System

A customer intelligence application built with **LangGraph, LangChain, and Qwen 3** that uses multiple specialized AI agents to analyze customer profiles, order histories, purchasing behavior, and customer insights.

The application uses a dynamic supervisor agent to determine which specialized agents are required to answer a user's question. It runs locally using **Ollama** and reads customer and order information from JSON files.

## Architecture

The application follows a supervisor-based multi-agent architecture. LangGraph manages workflow orchestration, conditional routing, and agent execution.

```text
                    User Question
                          |
                          v
                 Customer Validation
                          |
                          v
                  Supervisor Agent
                          |
                  Agent Selection
                          |
             +------------+------------+
             |            |            |
             v            v            v
        Customer       Order       Analytics
         Agent         Agent         Agent
             |            |            |
             +------------+------------+
                          |
                          v
                   Response Agent
                          |
                          v
                    Final Answer
```

## Agents

| Agent | Responsibility |
|---|---|
| Supervisor Agent | Analyzes the user's question and dynamically selects the required agents using Qwen 3. |
| Customer Agent | Retrieves customer profile information directly from the customer JSON file. |
| Order Agent | Retrieves order history and calculates spending and order statistics. |
| Analytics Agent | Analyzes purchasing behavior, product interests, and customer insights. |
| Response Agent | Combines the available agent results and generates the final response. |

## Technologies

- **Python** – Application development.
- **LangGraph** – Multi-agent workflow orchestration and conditional routing.
- **LangChain** – LLM integration.
- **Qwen 3** – Large language model.
- **Ollama** – Local LLM execution.
- **JSON** – Customer and order data storage.

## Project Structure

```text
customer-multi-agent/
│
├── agents/
│   ├── __init__.py
│   ├── supervisor_agent.py
│   ├── customer_agent.py
│   ├── order_agent.py
│   ├── analytics_agent.py
│   └── response_agent.py
│
├── data/
│   ├── customers.json
│   └── orders.json
│
├── llm.py
├── state.py
├── graph.py
├── main.py
├── requirements.txt
├── .env.example
└── .gitignore
```

## How It Works

1. The user enters a customer ID and submits a natural-language question.
2. The application validates the customer ID.
3. The Supervisor Agent analyzes the question using Qwen 3.
4. The supervisor dynamically selects the specialized agents required to answer the question.
5. LangGraph routes execution to the selected agents.
6. Specialized agents retrieve and analyze the relevant information.
7. The Response Agent combines the results and generates the final answer.

### Dynamic Agent Selection

The supervisor selects agents according to the user's request.

| User Question | Selected Agents |
|---|---|
| Show customer profile information. | Customer Agent |
| What is the customer's membership? | Customer Agent |
| How much has the customer spent? | Order Agent |
| Show the customer's order history. | Order Agent |
| Analyze purchasing behavior. | Customer, Order, Analytics |
| Generate a complete customer report. | Customer, Order, Analytics |

If the supervisor cannot interpret the LLM response, a keyword-based fallback is used to select agents.

## Key Features

- **Dynamic Agent Selection:** The supervisor uses Qwen 3 to determine which agents are required.
- **Specialized Agents:** Each agent focuses on a particular customer intelligence responsibility.
- **Conditional Routing:** LangGraph executes only the selected agents.
- **Local LLM:** Runs Qwen 3 locally through Ollama.
- **JSON Data Sources:** Customer profiles and order histories are stored in separate JSON files.
- **Customer Analytics:** Analyzes purchasing patterns and customer information.
- **Fallback Handling:** Provides alternative agent selection and response handling when LLM output is unavailable or invalid.
- **Modular Architecture:** Agents can be extended or replaced independently.

## Getting Started

### Prerequisites

- Python 3
- [Ollama](https://ollama.com/)
- Git

### 1. Clone the Repository

```bash
git clone <repository-url>
cd customer-multi-agent
```

### 2. Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

For Windows:

```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download Qwen 3

```bash
ollama pull qwen3:8b
```

### 5. Configure Environment Variables

Create a `.env` file:

```env
OLLAMA_MODEL=qwen3:8b
OLLAMA_BASE_URL=http://localhost:11434
```

### 6. Start Ollama

```bash
ollama serve
```

If Ollama is already running, this step is unnecessary.

### 7. Run the Application

```bash
python3 main.py
```

## Example Usage

```text
============================================================
 CUSTOMER INTELLIGENCE MULTI-AGENT SYSTEM
 LangGraph + Qwen 3 + Ollama
============================================================

Enter Customer ID: C001

Example questions:
1. Show me customer information.
2. How much has this customer spent?
3. Analyze this customer's purchasing behavior.
4. Give me a complete customer report.

Ask a question: Show me the customer's profile and membership information.
```

The supervisor selects the Customer Agent for this request, avoiding unnecessary execution of the other agents.
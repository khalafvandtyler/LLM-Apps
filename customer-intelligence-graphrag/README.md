# Customer Intelligence GraphRAG

An open-source, AI-powered customer analytics application that uses **GraphRAG (Graph Retrieval-Augmented Generation)** to understand customer behavior, purchasing patterns, order history, payment activity, product interests, and customer relationships.

The application combines a knowledge graph, vector embeddings, and open-source Large Language Models (LLMs) to provide contextual customer insights and natural-language analytics.

## Features

- **Customer 360 Analysis:** Understand individual customers through their profiles, orders, payments, searches, and reviews.
- **Order History Analysis:** Explore customer purchasing patterns, order frequency, and spending behavior.
- **Semantic Search:** Find customers and products based on the meaning of their search activity.
- **Customer Segmentation:** Identify customer groups based on purchasing behavior and engagement.
- **Product Analytics:** Discover popular products and purchasing trends.
- **Knowledge Graph:** Connect customers, products, orders, payments, searches, and reviews through relationships.
- **GraphRAG:** Combine graph-based retrieval and vector similarity search to retrieve relevant customer context.
- **Natural Language Analytics:** Ask questions about customers and business data using an open-source LLM.
- **REST API:** Access customer intelligence and analytics through FastAPI.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Knowledge Graph | Neo4j |
| Graph Database | Cypher |
| Embedding Model | Sentence Transformers |
| LLM Runtime | Ollama |
| Language Model | Qwen 2.5 |
| API Framework | FastAPI |
| Data Format | JSON |
| Containerization | Docker |

## Architecture

The application follows a GraphRAG architecture that combines structured relationships with semantic retrieval.

```text
                  JSON DATA
                      |
                      v
              Data Ingestion
                      |
                      v
               Data Processing
                      |
             +--------+--------+
             |                 |
             v                 v
       Knowledge Graph    Text Embeddings
           (Neo4j)       (Sentence Transformers)
             |                 |
             +--------+--------+
                      |
                      v
              GraphRAG Retrieval
                      |
                      v
              Customer Context
                      |
                      v
              Open-Source LLM
                   (Ollama)
                      |
                      v
              Customer Insights
              & Business Analytics
```

### How It Works

1. **Data Ingestion:** Load customer, order, product, payment, search, and review records from JSON files.
2. **Knowledge Graph Construction:** Create graph nodes and relationships in Neo4j.
3. **Vector Embeddings:** Convert customer profiles and search activity into numerical vector representations.
4. **Semantic Retrieval:** Retrieve relevant customers and activities using vector similarity.
5. **Graph Retrieval:** Follow graph relationships to retrieve relevant orders, products, payments, and customer activity.
6. **LLM Analysis:** Provide the retrieved context to an open-source LLM to generate natural-language insights.

## Knowledge Graph Model

The application represents business data as a connected knowledge graph.

### Nodes

- `Customer`
- `Order`
- `OrderItem`
- `Product`
- `Payment`
- `Search`
- `Review`

### Relationships

```text
(Customer)-[:PLACED]->(Order)

(Order)-[:CONTAINS]->(OrderItem)

(OrderItem)-[:REFERENCES]->(Product)

(Customer)-[:MADE]->(Payment)

(Customer)-[:SEARCHED]->(Search)

(Customer)-[:WROTE]->(Review)

(Review)-[:REVIEWS]->(Product)
```

This graph makes it possible to explore relationships between customer activity, product interests, and purchasing history.

## Prerequisites

Install the following before running the application:

- Python 3.10+
- Docker and Docker Compose
- Ollama
- Git

## Installation

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd customer-graphrag
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

Activate it:

**macOS / Linux**

```bash
source .venv/bin/activate
```

**Windows**

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create your local environment file:

```bash
cp .env.example .env
```

Update the Neo4j and Ollama configuration in `.env`.

Example:

```env
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=change-this-password

OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:7b

EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

### 5. Install Docker and Start Neo4j

```bash
docker compose up -d
```

Neo4j Browser:

```text
http://localhost:7474
```

### 6. Install and start the LLM

Install Ollama from:

https://ollama.com/

Download the model:

```bash
ollama pull qwen2.5:7b
```

Make sure Ollama is running:

```bash
ollama serve
```

### 7. Build the knowledge graph

Run the graph ingestion process:

```bash
python3 -m app.build_graph
```

This loads the JSON data, creates graph nodes and relationships, and generates vector embeddings.

### 8. Start the API

```bash
uvicorn app.main:app --reload
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## API Examples


### Ask Customer Intelligence Questions

```http
POST /ask
Content-Type: application/json
```

Example request:

```json
{
  "customer_id": "C001",
  "question": "Analyze this customer's purchasing behavior and order history."
}
```

Example global analytics request:

```json
{
  "question": "Find customers interested in environmentally friendly products."
}
```

## Example Business Questions

The application is designed to answer questions such as:

- What is this customer's purchasing history?
- Which products does this customer frequently purchase?
- How much has this customer spent?
- Which customers frequently search for products but have not purchased them?
- Which products are most popular?
- What are the purchasing patterns of high-spending customers?
- Which customers have similar interests?
- What products are customers searching for most frequently?
- Which customers have not placed an order recently?

### Health Check

```http
GET /health
```

### Customer Metrics

```http
GET /customers/C001/metrics
```

Returns customer metrics such as total spending, number of orders, and purchasing activity.

### Customer Segmentation

```http
GET /analytics/segments
```

### Top Products

```http
GET /analytics/top-products
```

## Why GraphRAG?

Traditional RAG primarily retrieves relevant documents using vector similarity.

GraphRAG combines semantic retrieval with relationships stored in a knowledge graph.

For example, when analyzing a customer, the application can:

1. Retrieve a customer using semantic similarity.
2. Find the customer's connected orders.
3. Identify products associated with those orders.
4. Retrieve payment and search history.
5. Provide the collected context to an LLM.

This makes it possible to answer questions that require understanding both the meaning of customer activity and the relationships between business entities.
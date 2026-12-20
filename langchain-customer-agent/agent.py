from langchain.agents import create_agent
from langchain_ollama import ChatOllama

from tools import (
    search_customers,
    get_customer_details,
    get_customer_orders,
    get_customer_payments,
    summarize_customer_activity,
)

llm = ChatOllama(model="qwen3", temperature=0)

tools = [
    search_customers,
    get_customer_details,
    get_customer_orders,
    get_customer_payments,
    summarize_customer_activity,
]

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=(
        "You are a customer information assistant. "
        "Use the provided tools to answer questions about customers, orders, and payments. "
        "Never invent customer records or transaction details. "
        "When useful, summarize results clearly and include currency. "
        "The sample transaction data is for demonstration only."
    ),
)

def run_agent(question: str) -> str:
    result = agent.invoke({
        "messages": [{"role": "user", "content": question}]
    })
    return result["messages"][-1].content

if __name__ == "__main__":
    print("Customer AI Agent is running. Type 'exit' to quit.")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue
        try:
            print("\nAgent:", run_agent(question))
        except Exception as exc:
            print(f"\nError: {exc}")

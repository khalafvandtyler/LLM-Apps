from dotenv import load_dotenv

from graph import customer_graph


load_dotenv()


def main():

    print("=" * 60)
    print(" CUSTOMER INTELLIGENCE MULTI-AGENT SYSTEM")
    print(" LangGraph + Qwen 3 + Ollama")
    print("=" * 60)

    customer_id = input(
        "\nEnter Customer ID: "
    ).strip().upper()

    if not customer_id:

        print("Customer ID is required.")
        return

    print("\nExample questions:")

    print("1. Show me customer information.")
    print("2. How much has this customer spent?")
    print("3. Analyze this customer's purchasing behavior.")
    print("4. Give me a complete customer report.")

    user_query = input(
        "\nAsk a question: "
    ).strip()

    if not user_query:

        print("A question is required.")
        return

    initial_state = {

        "customer_id": customer_id,

        "user_query": user_query,

        "selected_agents": [],

        "completed_agents": [],

        "customer_info": None,

        "order_info": None,

        "analytics": None,

        "final_answer": None,

        "error": None
    }

    try:

        result = customer_graph.invoke(
            initial_state,
            config={
                "recursion_limit": 20
            }
        )

        print("\n" + "=" * 60)
        print(" AGENT EXECUTION SUMMARY")
        print("=" * 60)

        print("\nSelected agents:")

        for agent in result.get("selected_agents", []):
            print(f" - {agent}")

        print("\nCompleted agents:")

        for agent in result.get("completed_agents", []):
            print(f" - {agent}")

        print("\n" + "=" * 60)
        print(" FINAL RESPONSE")
        print("=" * 60)

        print(
            result.get(
                "final_answer",
                "No response generated."
            )
        )

        print("\n" + "=" * 60)
        print(" ANALYSIS COMPLETED")
        print("=" * 60)

    except Exception as exception:

        print("\nApplication error:")
        print(exception)


if __name__ == "__main__":
    main()
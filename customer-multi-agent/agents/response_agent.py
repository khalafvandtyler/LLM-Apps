
from langchain_core.messages import HumanMessage
from llm import llm


def response_agent(state):

    print("\n[Response Agent] Generating final response...")

    if state.get("error"):
        return {
            "final_answer": state["error"]
        }

    available_results = []

    if state.get("customer_info"):
        available_results.append(
            "CUSTOMER INFORMATION:\n"
            + state["customer_info"]
        )

    if state.get("order_info"):
        available_results.append(
            "ORDER INFORMATION:\n"
            + state["order_info"]
        )

    if state.get("analytics"):
        available_results.append(
            "CUSTOMER ANALYTICS:\n"
            + state["analytics"]
        )

    if not available_results:
        return {
            "final_answer": (
                "No information was available to answer the question."
            )
        }

    results_text = "\n\n".join(available_results)

    prompt = f"""
You are the final response agent in a customer intelligence system.

USER QUESTION:
{state["user_query"]}

CUSTOMER ID:
{state["customer_id"]}

INFORMATION FROM SPECIALIZED AGENTS:

{results_text}

Instructions:
- Answer the original user question.
- Use only the information provided.
- Do not invent missing information.
- Do not claim an agent executed if it did not.
- Display financial amounts in CAD when applicable.
- Use headings and bullet points where appropriate.
"""

    try:
        response = llm.invoke(
            [HumanMessage(content=prompt)]
        )

        answer = response.content

        if isinstance(answer, list):
            answer = "".join(
                item.get("text", "")
                for item in answer
                if isinstance(item, dict)
            )

        answer = answer.strip() if answer else ""

        if answer:
            return {"final_answer": answer}

    except Exception as exception:
        print(f"[Response Agent] LLM error: {exception}")

    # Fallback if the LLM returns empty content or fails.
    return {
        "final_answer": results_text
    }

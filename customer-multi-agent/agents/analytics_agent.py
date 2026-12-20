from langchain_core.messages import HumanMessage

from llm import llm


def analytics_agent(state):

    print("\n[Analytics Agent] Analyzing customer behavior...")

    prompt = f"""
You are a customer analytics specialist.

Analyze the following customer information.

CUSTOMER PROFILE:
{state["customer_info"]}

ORDER HISTORY:
{state["order_info"]}

Generate a customer analytics report.

Include:

1. Customer overview
2. Purchasing behavior
3. Product interests
4. Customer value
5. Business opportunities
6. Customer engagement recommendations

Only make conclusions supported by the supplied information.

Distinguish actual facts from potential opportunities.
Do not invent information.
"""

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    return {
        "analytics": response.content,
        "completed_agents": (
            state.get("completed_agents", [])
            + ["analytics_agent"]
        )
    }
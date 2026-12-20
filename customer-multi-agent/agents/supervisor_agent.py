
import json
import re

from langchain_core.messages import HumanMessage
from llm import llm


AVAILABLE_AGENTS = [
    "customer_agent",
    "order_agent",
    "analytics_agent"
]


def fallback_agent_selection(user_query):
    """Select agents using keywords if the LLM response is invalid."""

    query = user_query.lower()

    analytics_keywords = [
        "analyze", "analysis", "behavior", "behaviour",
        "insight", "pattern", "opportunity",
        "recommendation", "complete report"
    ]

    order_keywords = [
        "order", "purchase", "product", "spend",
        "spent", "payment", "history", "total"
    ]

    customer_keywords = [
        "customer", "profile", "name", "email",
        "membership", "location", "address",
        "registration", "joined"
    ]

    if any(word in query for word in analytics_keywords):
        return AVAILABLE_AGENTS.copy()

    selected = []

    if any(word in query for word in customer_keywords):
        selected.append("customer_agent")

    if any(word in query for word in order_keywords):
        selected.append("order_agent")

    # If no keyword matches, use the customer agent.
    if not selected:
        selected = ["customer_agent"]

    return selected


def supervisor_agent(state):

    print("\n[Supervisor] Analyzing user request...")

    prompt = f"""
You are the supervisor of a customer intelligence multi-agent system.

Select only the agents required to answer the user's question.

AVAILABLE AGENTS:

customer_agent:
- Customer profile
- Name
- Email
- Location
- Membership
- Registration date

order_agent:
- Order history
- Products purchased
- Total spending
- Order status
- Order statistics

analytics_agent:
- Purchasing behavior
- Customer insights
- Product interests
- Business opportunities
- Customer analysis

USER QUESTION:
{state["user_query"]}

CUSTOMER ID:
{state["customer_id"]}

RULES:

1. Customer profile questions require customer_agent.
2. Order and spending questions require order_agent.
3. Purchasing behavior and analytics questions require all three agents.
4. Complete customer reports require all three agents.
5. If analytics_agent is selected, also select customer_agent and order_agent.
6. Do not select unnecessary agents.

Return only this JSON structure:

{{
    "selected_agents": ["customer_agent"],
    "reason": "The user requested customer profile information."
}}
"""

    try:
        response = llm.bind(format="json").invoke(
            [HumanMessage(content=prompt)]
        )

        content = response.content

        if isinstance(content, list):
            content = "".join(
                item.get("text", "")
                for item in content
                if isinstance(item, dict)
            )

        content = content.strip()

        if not content:
            raise ValueError("Qwen returned an empty response.")

        # Extract JSON if the model adds surrounding text.
        match = re.search(r"\{.*\}", content, re.DOTALL)

        if not match:
            raise ValueError("No JSON object found in response.")

        decision = json.loads(match.group(0))

        selected = decision.get("selected_agents", [])

        if not isinstance(selected, list):
            raise ValueError("Invalid selected_agents value.")

        selected = [
            agent for agent in selected
            if agent in AVAILABLE_AGENTS
        ]

        if "analytics_agent" in selected:
            selected.extend([
                agent for agent in ["customer_agent", "order_agent"]
                if agent not in selected
            ])

        selected = [
            agent for agent in AVAILABLE_AGENTS
            if agent in selected
        ]

        if not selected:
            raise ValueError("No valid agents selected.")

        reason = decision.get("reason", "No reason provided.")

    except Exception as exception:
        print(f"[Supervisor] Decision error: {exception}")
        print("[Supervisor] Using keyword-based fallback.")

        selected = fallback_agent_selection(state["user_query"])
        reason = "Selected using fallback keyword matching."

    print(f"[Supervisor] Selected: {selected}")
    print(f"[Supervisor] Reason: {reason}")

    return {
        "selected_agents": selected,
        "completed_agents": [],
        "error": None
    }

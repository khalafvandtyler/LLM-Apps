import json

from pathlib import Path

from langgraph.graph import StateGraph, START, END

from state import AgentState

from agents.supervisor_agent import supervisor_agent
from agents.customer_agent import customer_agent
from agents.order_agent import order_agent
from agents.analytics_agent import analytics_agent
from agents.response_agent import response_agent


CUSTOMERS_FILE = (
    Path(__file__).resolve().parent
    / "data"
    / "customers.json"
)


def validate_customer(state: AgentState):

    with open(CUSTOMERS_FILE, "r", encoding="utf-8") as file:
        customers = json.load(file)

    customer_exists = any(
        customer["customer_id"] == state["customer_id"]
        for customer in customers
    )

    if not customer_exists:

        return {
            "error": f"Customer {state['customer_id']} was not found."
        }

    return {
        "error": None
    }


def route_after_validation(state: AgentState):

    if state.get("error"):
        return "response_agent"

    return "supervisor_agent"


def route_next(state: AgentState):

    if state.get("error"):
        return "response_agent"

    selected_agents = state.get("selected_agents", [])
    completed_agents = state.get("completed_agents", [])

    # Find the next agent selected by the supervisor
    for agent in selected_agents:

        if agent not in completed_agents:

            print(f"[Supervisor] Routing to {agent}")

            return agent

    # All selected agents have completed
    return "response_agent"


def build_graph():

    workflow = StateGraph(AgentState)

    # Register nodes
    workflow.add_node(
        "validate_customer",
        validate_customer
    )

    workflow.add_node(
        "supervisor_agent",
        supervisor_agent
    )

    workflow.add_node(
        "customer_agent",
        customer_agent
    )

    workflow.add_node(
        "order_agent",
        order_agent
    )

    workflow.add_node(
        "analytics_agent",
        analytics_agent
    )

    workflow.add_node(
        "response_agent",
        response_agent
    )

    # Start
    workflow.add_edge(
        START,
        "validate_customer"
    )

    # Validate customer before running agents
    workflow.add_conditional_edges(
        "validate_customer",
        route_after_validation,
        {
            "supervisor_agent": "supervisor_agent",
            "response_agent": "response_agent"
        }
    )

    # Supervisor chooses the first agent
    workflow.add_conditional_edges(
        "supervisor_agent",
        route_next,
        {
            "customer_agent": "customer_agent",
            "order_agent": "order_agent",
            "analytics_agent": "analytics_agent",
            "response_agent": "response_agent"
        }
    )

    # Dynamic routing after each specialized agent
    routing = {
        "customer_agent": "customer_agent",
        "order_agent": "order_agent",
        "analytics_agent": "analytics_agent",
        "response_agent": "response_agent"
    }

    workflow.add_conditional_edges(
        "customer_agent",
        route_next,
        routing
    )

    workflow.add_conditional_edges(
        "order_agent",
        route_next,
        routing
    )

    workflow.add_conditional_edges(
        "analytics_agent",
        route_next,
        routing
    )

    # Final response
    workflow.add_edge(
        "response_agent",
        END
    )

    return workflow.compile()


customer_graph = build_graph()
from typing import TypedDict, Optional


class AgentState(TypedDict):

    # User input
    customer_id: str
    user_query: str

    # Supervisor decisions
    selected_agents: list[str]
    completed_agents: list[str]

    # Agent results
    customer_info: Optional[str]
    order_info: Optional[str]
    analytics: Optional[str]

    # Final response
    final_answer: Optional[str]
    error: Optional[str]
"""
LangGraph agent state schema.
"""

from typing import TypedDict, List, Optional, Annotated
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage


class AgentState(TypedDict):
    """State passed between LangGraph nodes."""
    messages: Annotated[List[BaseMessage], add_messages]

    # Intent classification
    intent: Optional[str]               # "log" | "edit" | "search" | "summarize" | "info"

    # Raw user input
    user_input: str

    # Extracted structured data from LLM
    extracted_data: Optional[dict]

    # DB operation results
    interaction_id: Optional[int]
    interaction_saved: bool

    # AI suggestions
    follow_up_suggestions: List[str]

    # Final response to surface to the frontend
    final_response: str
    action_taken: str                   # "logged" | "edited" | "searched" | "info"

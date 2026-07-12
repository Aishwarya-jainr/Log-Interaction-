"""
LangGraph StateGraph for the HCP CRM AI Agent.

Graph flow:
  START → classify_intent_node
    ├─ "log"       → extract_node → log_node → suggest_node → format_node → END
    ├─ "edit"      → extract_node → edit_node → format_node → END
    ├─ "search"    → search_node → format_node → END
    ├─ "summarize" → summarize_node → format_node → END
    └─ "info"      → info_node → END

Each node uses Groq LLMs (gemma2-9b-it primary, llama-3.3-70b-versatile for suggestions).
"""

import json
import os
from datetime import date
from typing import Literal

from langchain_core.messages import HumanMessage, AIMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END

from backend.agent.state import AgentState
from backend.agent.prompts import INTENT_CLASSIFIER_PROMPT, GENERAL_ASSISTANT_PROMPT
from backend.agent.tools import (
    extract_entities,
    log_interaction,
    edit_interaction,
    suggest_follow_ups,
    search_hcp,
    summarize_notes,
)

# ── LLM Instances (lazy-initialized to allow import without API key) ────────────
_llm_primary = None
_llm_large = None

def _get_llm_primary():
    global _llm_primary
    if _llm_primary is None:
        _llm_primary = ChatGroq(
            api_key=os.getenv("GROQ_API_KEY", ""),
            model="llama-3.1-8b-instant",
            temperature=0.1,
        )
    return _llm_primary

def _get_llm_large():
    global _llm_large
    if _llm_large is None:
        _llm_large = ChatGroq(
            api_key=os.getenv("GROQ_API_KEY", ""),
            model="llama-3.3-70b-versatile",
            temperature=0.3,
        )
    return _llm_large


# Keywords that ALWAYS mean the user is providing data to log
_LOG_KEYWORDS = {
    # name indicators
    "name is", "hcp is", "doctor is", "dr.", "met ", "visited", "spoke with", "called",
    # field indicators  
    "sentiment", "positive", "negative", "neutral", "discussed", "topics",
    "materials", "brochure", "sample", "distributed", "shared", "date", "time",
    "outcome", "follow", "attendee", "hospital", "clinic",
    # pharma terms
    "efficacy", "trial", "phase", "drug", "product", "dose", "mg", "ml",
}

_SEARCH_KEYWORDS = {"find all", "show me", "list all", "search for", "find interactions"}
_EDIT_KEYWORDS = {"change the", "update the", "edit the", "correct the", "modify the"}
_INFO_KEYWORDS = {"how do i", "what is", "how does", "explain", "help me understand"}


def _rule_based_intent(text: str) -> str | None:
    """Fast keyword-based pre-classifier. Returns intent string or None to fall back to LLM."""
    t = text.lower()
    if any(kw in t for kw in _EDIT_KEYWORDS):
        return "edit"
    if any(kw in t for kw in _SEARCH_KEYWORDS):
        return "search"
    if any(kw in t for kw in _INFO_KEYWORDS) and len(t) < 60:
        return "info"
    if any(kw in t for kw in _LOG_KEYWORDS):
        return "log"
    # Short messages that look like names (capital letter words, no question mark)
    words = text.strip().split()
    if len(words) <= 6 and "?" not in text:
        return "log"  # Treat short data snippets as log by default
    return None  # Fall back to LLM


def classify_intent_node(state: AgentState) -> AgentState:
    """Classify user intent — keyword rules first, LLM fallback."""
    user_input = state["user_input"]

    # Try fast rule-based classification first
    intent_raw = _rule_based_intent(user_input)

    # Fall back to LLM only for longer ambiguous messages
    if intent_raw is None:
        response = _get_llm_primary().invoke([
            {"role": "system", "content": INTENT_CLASSIFIER_PROMPT},
            {"role": "user", "content": user_input},
        ])
        intent_raw = response.content.strip().lower().split()[0]  # take first word only
        if intent_raw not in {"log", "edit", "search", "summarize", "info"}:
            intent_raw = "log"

    return {
        **state,
        "intent": intent_raw,
        "messages": state.get("messages", []) + [HumanMessage(content=user_input)],
    }


def extract_node(state: AgentState) -> AgentState:
    """Extract entities from user_input using the extract_entities tool."""
    extracted = extract_entities.invoke({"text": state["user_input"]})
    return {**state, "extracted_data": extracted}


def log_node(state: AgentState) -> AgentState:
    """Persist interaction to DB using the log_interaction tool."""
    data = state.get("extracted_data") or {}
    suggestions = state.get("follow_up_suggestions", [])

    result = log_interaction.invoke({
        "hcp_name": data.get("hcp_name") or "",
        "interaction_type": data.get("interaction_type") or "Meeting",
        "date_str": data.get("date") or date.today().isoformat(),
        "time_str": data.get("time") or "",
        "attendees": data.get("attendees") or "",
        "topics_discussed": data.get("topics_discussed") or "",
        "materials_shared": json.dumps(data.get("materials_shared") or []),
        "samples_distributed": json.dumps(data.get("samples_distributed") or []),
        "sentiment": data.get("sentiment") or "Neutral",
        "outcomes": data.get("outcomes") or "",
        "follow_up_actions": data.get("follow_up_actions") or "",
        "follow_up_suggestions": json.dumps(suggestions),
        "raw_chat_input": state["user_input"],
    })

    return {
        **state,
        "interaction_id": result.get("interaction_id"),
        "interaction_saved": result.get("success", False),
        "action_taken": "logged",
    }


def edit_node(state: AgentState) -> AgentState:
    """Update an existing interaction using the edit_interaction tool."""
    data = state.get("extracted_data") or {}
    interaction_id = state.get("interaction_id")

    if not interaction_id:
        return {
            **state,
            "final_response": "I couldn't find which interaction to edit. Please provide an interaction ID.",
            "action_taken": "info",
        }

    # Build update payload from extracted data (skip None values)
    updates = {k: v for k, v in data.items() if v is not None}
    result = edit_interaction.invoke({
        "interaction_id": interaction_id,
        "field_updates": json.dumps(updates),
    })

    return {
        **state,
        "interaction_saved": result.get("success", False),
        "action_taken": "edited",
    }


def suggest_node(state: AgentState) -> AgentState:
    """Generate follow-up suggestions using the suggest_follow_ups tool."""
    data = state.get("extracted_data") or {}
    summary = (
        f"HCP: {data.get('hcp_name', 'Unknown')}\n"
        f"Topics: {data.get('topics_discussed', '')}\n"
        f"Sentiment: {data.get('sentiment', 'Neutral')}\n"
        f"Materials: {', '.join(data.get('materials_shared') or [])}\n"
        f"Outcomes: {data.get('outcomes', '')}"
    )
    suggestions = suggest_follow_ups.invoke({"interaction_summary": summary})
    return {**state, "follow_up_suggestions": suggestions}


def search_node(state: AgentState) -> AgentState:
    """Search HCP database."""
    query = state["user_input"]
    results = search_hcp.invoke({"query": query})
    result_text = "\n".join(
        [f"• {r['name']} – {r['specialty']} at {r['hospital']}" for r in results]
    ) if results else "No HCPs found matching your query."
    return {
        **state,
        "final_response": f"Found {len(results)} HCP(s):\n{result_text}",
        "action_taken": "searched",
    }


def summarize_node(state: AgentState) -> AgentState:
    """Summarize voice notes or long text."""
    summary = summarize_notes.invoke({"raw_notes": state["user_input"]})
    # After summarizing, treat it as extraction input
    extracted = extract_entities.invoke({"text": summary})
    return {
        **state,
        "extracted_data": extracted,
        "action_taken": "logged",
    }


def format_response_node(state: AgentState) -> AgentState:
    """
    Build the final user-facing response message.
    Matches the specified format:
    'Interaction logged successfully! The details (HCP Name, Date, Sentiments and materials)
     have been automatically populated based on your summary. Would you like me to suggest
     a specific follow-up action, such as scheduling a meeting?'
    """
    action = state.get("action_taken", "logged")
    data = state.get("extracted_data") or {}

    if action == "logged":
        # Build list of populated fields
        filled = []
        if data.get("hcp_name"):
            filled.append("HCP Name")
        if data.get("date"):
            filled.append("Date")
        if data.get("sentiment"):
            filled.append("Sentiment")
        if data.get("materials_shared"):
            filled.append("Materials")
        if data.get("topics_discussed"):
            filled.append("Topics Discussed")
        if data.get("interaction_type"):
            filled.append("Interaction Type")

        filled_str = ", ".join(filled) if filled else "interaction details"

        response = (
            f"Interaction logged successfully! The details ({filled_str}) have been "
            f"automatically populated based on your summary. "
            f"Would you like me to suggest a specific follow-up action, "
            f"such as scheduling a meeting?"
        )
    elif action == "edited":
        response = (
            "Interaction updated successfully! The changes have been saved. "
            "Is there anything else you'd like to modify?"
        )
    else:
        response = state.get("final_response", "Done! Let me know if you need anything else.")

    ai_message = AIMessage(content=response)
    return {
        **state,
        "final_response": response,
        "messages": state.get("messages", []) + [ai_message],
    }


def info_node(state: AgentState) -> AgentState:
    """Handle general help/info requests."""
    response = _get_llm_primary().invoke([
        {"role": "system", "content": GENERAL_ASSISTANT_PROMPT},
        {"role": "user", "content": state["user_input"]},
    ])
    reply = response.content.strip()
    return {
        **state,
        "final_response": reply,
        "action_taken": "info",
        "messages": state.get("messages", []) + [AIMessage(content=reply)],
    }


# ── Routing Logic ─────────────────────────────────────────────────────────────

def route_by_intent(state: AgentState) -> Literal["extract", "search", "summarize_flow", "info"]:
    intent = state.get("intent", "log")
    if intent in {"log", "edit"}:
        return "extract"
    elif intent == "search":
        return "search"
    elif intent == "summarize":
        return "summarize_flow"
    else:
        return "info"


def route_after_extract(state: AgentState) -> Literal["log", "edit"]:
    intent = state.get("intent", "log")
    return "log" if intent == "log" else "edit"


# ── Build Graph ───────────────────────────────────────────────────────────────

def build_agent_graph():
    """Compile and return the LangGraph StateGraph for the HCP CRM agent."""
    graph = StateGraph(AgentState)

    # Nodes
    graph.add_node("classify_intent", classify_intent_node)
    graph.add_node("extract", extract_node)
    graph.add_node("log", log_node)
    graph.add_node("edit", edit_node)
    graph.add_node("suggest", suggest_node)
    graph.add_node("search", search_node)
    graph.add_node("summarize_flow", summarize_node)
    graph.add_node("format_response", format_response_node)
    graph.add_node("info", info_node)

    # Edges
    graph.add_edge(START, "classify_intent")

    # After classification, route by intent
    graph.add_conditional_edges(
        "classify_intent",
        route_by_intent,
        {
            "extract": "extract",
            "search": "search",
            "summarize_flow": "summarize_flow",
            "info": "info",
        },
    )

    # After extraction, route to log or edit
    graph.add_conditional_edges(
        "extract",
        route_after_extract,
        {"log": "suggest", "edit": "edit"},
    )

    # For log: suggest first (needs extracted data), then log, then format
    graph.add_edge("suggest", "log")
    graph.add_edge("log", "format_response")

    # For edit: format response directly
    graph.add_edge("edit", "format_response")

    # Summarize → suggest → log → format
    graph.add_edge("summarize_flow", "suggest")

    # Search and info → format_response or END
    graph.add_edge("search", "format_response")
    graph.add_edge("info", END)
    graph.add_edge("format_response", END)

    return graph.compile()


# Singleton compiled graph
agent_graph = build_agent_graph()

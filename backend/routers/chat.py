"""
AI Chat endpoint – runs the LangGraph agent and returns structured response.
"""

from fastapi import APIRouter
from backend.schemas import ChatRequest, ChatResponse, ExtractedData
from backend.agent.graph import agent_graph

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest):
    """
    Main AI chat endpoint.
    Runs the LangGraph agent pipeline:
      classify_intent → extract_entities → suggest_follow_ups → log_interaction → format_response

    Returns:
      - response: Human-friendly confirmation message
      - extracted_data: Structured fields to auto-fill the form
      - follow_up_suggestions: 3 AI-generated next steps
      - interaction_id: DB ID of the logged/edited record
      - action_taken: "logged" | "edited" | "searched" | "info"
    """
    initial_state = {
        "user_input": payload.message,
        "interaction_id": payload.interaction_id,
        "messages": [],
        "intent": None,
        "extracted_data": None,
        "interaction_saved": False,
        "follow_up_suggestions": [],
        "final_response": "",
        "action_taken": "info",
    }

    try:
        final_state = agent_graph.invoke(initial_state)
    except Exception as e:
        return ChatResponse(
            response=f"I encountered an error processing your request. Please try again. ({str(e)[:100]})",
            action_taken="info",
        )

    extracted = final_state.get("extracted_data")
    extracted_model = None
    if extracted and isinstance(extracted, dict):
        extracted_model = ExtractedData(
            hcp_name=extracted.get("hcp_name"),
            interaction_type=extracted.get("interaction_type"),
            date=extracted.get("date"),
            time=extracted.get("time"),
            attendees=extracted.get("attendees"),
            topics_discussed=extracted.get("topics_discussed"),
            materials_shared=extracted.get("materials_shared") or [],
            samples_distributed=extracted.get("samples_distributed") or [],
            sentiment=extracted.get("sentiment"),
            outcomes=extracted.get("outcomes"),
            follow_up_actions=extracted.get("follow_up_actions"),
        )

    return ChatResponse(
        response=final_state.get("final_response", "Done!"),
        extracted_data=extracted_model,
        follow_up_suggestions=final_state.get("follow_up_suggestions", []),
        interaction_id=final_state.get("interaction_id"),
        action_taken=final_state.get("action_taken", "info"),
    )

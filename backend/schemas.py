"""
Pydantic schemas for request/response validation.
"""

from typing import List, Optional, Any
from pydantic import BaseModel
from datetime import datetime


# ── HCP ──────────────────────────────────────────────────────────────────────

class HCPBase(BaseModel):
    name: str
    specialty: Optional[str] = None
    hospital: Optional[str] = None
    territory: Optional[str] = None


class HCPCreate(HCPBase):
    pass


class HCPOut(HCPBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Interaction ───────────────────────────────────────────────────────────────

class InteractionCreate(BaseModel):
    hcp_id: Optional[int] = None
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = "Meeting"
    date: Optional[str] = None
    time: Optional[str] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    materials_shared: Optional[List[str]] = []
    samples_distributed: Optional[List[Any]] = []
    sentiment: Optional[str] = "Neutral"
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    follow_up_suggestions: Optional[List[str]] = []
    raw_chat_input: Optional[str] = None


class InteractionUpdate(BaseModel):
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = None
    date: Optional[str] = None
    time: Optional[str] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    materials_shared: Optional[List[str]] = None
    samples_distributed: Optional[List[Any]] = None
    sentiment: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    follow_up_suggestions: Optional[List[str]] = None


class InteractionOut(BaseModel):
    id: int
    hcp_id: Optional[int]
    hcp_name: Optional[str]
    interaction_type: Optional[str]
    date: Optional[str]
    time: Optional[str]
    attendees: Optional[str]
    topics_discussed: Optional[str]
    materials_shared: Optional[List[str]]
    samples_distributed: Optional[List[Any]]
    sentiment: Optional[str]
    outcomes: Optional[str]
    follow_up_actions: Optional[str]
    follow_up_suggestions: Optional[List[str]]
    raw_chat_input: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ── Chat ──────────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    interaction_id: Optional[int] = None  # For editing an existing interaction


class ExtractedData(BaseModel):
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = None
    date: Optional[str] = None
    time: Optional[str] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    materials_shared: Optional[List[str]] = []
    samples_distributed: Optional[List[str]] = []
    sentiment: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    extracted_data: Optional[ExtractedData] = None
    follow_up_suggestions: Optional[List[str]] = []
    interaction_id: Optional[int] = None
    action_taken: Optional[str] = None   # "logged" | "edited" | "searched" | "info"

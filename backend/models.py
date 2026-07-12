"""
SQLAlchemy ORM models for the CRM HCP module.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from backend.database import Base


class HCP(Base):
    """Healthcare Professional master record."""
    __tablename__ = "hcps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    specialty = Column(String(100))
    hospital = Column(String(255))
    territory = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)

    interactions = relationship("Interaction", back_populates="hcp")


class Interaction(Base):
    """Logged interaction between field rep and HCP."""
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_id = Column(Integer, ForeignKey("hcps.id"), nullable=True)
    hcp_name = Column(String(255))          # Denormalized for quick display
    interaction_type = Column(String(50), default="Meeting")  # Meeting, Call, Email, Conference
    date = Column(String(20))               # ISO date string YYYY-MM-DD
    time = Column(String(10))               # HH:MM
    attendees = Column(Text)
    topics_discussed = Column(Text)
    materials_shared = Column(JSON, default=list)   # List of material names
    samples_distributed = Column(JSON, default=list) # List of sample objects
    sentiment = Column(String(20), default="Neutral") # Positive / Neutral / Negative
    outcomes = Column(Text)
    follow_up_actions = Column(Text)
    follow_up_suggestions = Column(JSON, default=list)  # AI-generated suggestions
    raw_chat_input = Column(Text)           # Original chat message that triggered this log
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    hcp = relationship("HCP", back_populates="interactions")


class Material(Base):
    """Materials shared during an interaction (for detailed tracking)."""
    __tablename__ = "materials"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=False)
    name = Column(String(255))
    material_type = Column(String(50))   # Brochure, PDF, Slide, etc.
    created_at = Column(DateTime, default=datetime.utcnow)


class FollowUpAction(Base):
    """Concrete follow-up actions tied to an interaction."""
    __tablename__ = "follow_up_actions"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=False)
    action = Column(Text, nullable=False)
    due_date = Column(String(20))
    status = Column(String(20), default="Pending")  # Pending / Done / Cancelled
    created_at = Column(DateTime, default=datetime.utcnow)

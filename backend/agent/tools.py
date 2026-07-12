"""
LangGraph Tools for the HCP CRM AI Agent.

Five tools as required by the task:
  1. extract_entities      – Parse free text into structured interaction fields (gemma2-9b-it)
  2. log_interaction       – Save new interaction to SQLite DB
  3. edit_interaction      – Modify an existing interaction in the DB
  4. suggest_follow_ups    – Generate contextual follow-up suggestions (llama-3.3-70b-versatile)
  5. search_hcp            – Search the HCP master list
  6. summarize_notes       – Summarize long text / voice note transcripts (gemma2-9b-it)
"""

import json
import os
import re
from datetime import date, timedelta
from typing import Optional

from groq import Groq
from langchain_core.tools import tool

from backend.agent.prompts import (
    ENTITY_EXTRACTION_PROMPT,
    FOLLOW_UP_SUGGESTER_PROMPT,
    SUMMARIZE_NOTES_PROMPT,
    GENERAL_ASSISTANT_PROMPT,
)

# ── Groq clients ─────────────────────────────────────────────────────────────
_groq_client = Groq(api_key=os.getenv("GROQ_API_KEY", ""))

MODEL_PRIMARY = "llama-3.1-8b-instant"  # Fast, efficient for extraction (replaces decommissioned gemma2-9b-it)
MODEL_LARGE = "llama-3.3-70b-versatile"  # Better reasoning for summaries/suggestions


def _groq_chat(prompt: str, user_msg: str, model: str = MODEL_PRIMARY) -> str:
    """Helper: one-shot Groq completion."""
    resp = _groq_client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": user_msg},
        ],
        temperature=0.1,
        max_tokens=1024,
    )
    return resp.choices[0].message.content.strip()


def _parse_json_safely(text: str) -> dict | list:
    """Strip markdown code fences and parse JSON."""
    # Remove ```json ... ``` wrappers
    text = re.sub(r"```(?:json)?\s*", "", text)
    text = re.sub(r"```\s*", "", text)
    return json.loads(text.strip())


# ── Tool 1: extract_entities ──────────────────────────────────────────────────

@tool
def extract_entities(text: str) -> dict:
    """
    Extract structured HCP interaction data from a natural-language message.
    Uses Groq gemma2-9b-it for fast, accurate entity extraction.
    Returns a dict with keys: hcp_name, interaction_type, date, time, attendees,
    topics_discussed, materials_shared, samples_distributed, sentiment,
    outcomes, follow_up_actions.
    """
    today_str = date.today().isoformat()
    yesterday_str = (date.today() - timedelta(days=1)).isoformat()

    augmented_msg = (
        f"Today's date is {today_str}.\n"
        f"Yesterday was {yesterday_str}.\n\n"
        f"Message to extract from:\n{text}"
    )

    raw = _groq_chat(ENTITY_EXTRACTION_PROMPT, augmented_msg, model=MODEL_PRIMARY)

    try:
        data = _parse_json_safely(raw)
    except (json.JSONDecodeError, ValueError):
        # Fallback: return minimal structure with the text as topics
        data = {
            "hcp_name": None,
            "interaction_type": "Meeting",
            "date": None,
            "time": None,
            "attendees": None,
            "topics_discussed": text,
            "materials_shared": [],
            "samples_distributed": [],
            "sentiment": "Neutral",
            "outcomes": None,
            "follow_up_actions": None,
        }

    return data


# ── Tool 2: log_interaction ───────────────────────────────────────────────────

@tool
def log_interaction(
    hcp_name: str,
    interaction_type: str,
    date_str: str,
    time_str: str,
    attendees: str,
    topics_discussed: str,
    materials_shared: str,
    samples_distributed: str,
    sentiment: str,
    outcomes: str,
    follow_up_actions: str,
    follow_up_suggestions: str,
    raw_chat_input: str,
) -> dict:
    """
    Log a new HCP interaction to the SQLite database.
    Accepts all interaction fields as strings (JSON strings for list fields).
    Returns a dict with interaction_id and success status.

    This tool:
    - Persists structured data captured via form or chat
    - Links to HCP master record if available
    - Stores AI-generated follow-up suggestions alongside the record
    """
    from backend.database import SessionLocal
    from backend.models import Interaction, HCP

    # Parse list fields
    try:
        mats = json.loads(materials_shared) if materials_shared else []
    except (json.JSONDecodeError, TypeError):
        mats = [s.strip() for s in materials_shared.split(",") if s.strip()] if materials_shared else []

    try:
        samps = json.loads(samples_distributed) if samples_distributed else []
    except (json.JSONDecodeError, TypeError):
        samps = [s.strip() for s in samples_distributed.split(",") if s.strip()] if samples_distributed else []

    try:
        suggestions = json.loads(follow_up_suggestions) if follow_up_suggestions else []
    except (json.JSONDecodeError, TypeError):
        suggestions = []

    db = SessionLocal()
    try:
        # Try to match HCP name to master record
        hcp_id = None
        if hcp_name:
            hcp = db.query(HCP).filter(
                HCP.name.ilike(f"%{hcp_name.replace('Dr.', '').strip()}%")
            ).first()
            if hcp:
                hcp_id = hcp.id

        interaction = Interaction(
            hcp_id=hcp_id,
            hcp_name=hcp_name,
            interaction_type=interaction_type or "Meeting",
            date=date_str,
            time=time_str,
            attendees=attendees,
            topics_discussed=topics_discussed,
            materials_shared=mats,
            samples_distributed=samps,
            sentiment=sentiment or "Neutral",
            outcomes=outcomes,
            follow_up_actions=follow_up_actions,
            follow_up_suggestions=suggestions,
            raw_chat_input=raw_chat_input,
        )
        db.add(interaction)
        db.commit()
        db.refresh(interaction)
        return {"success": True, "interaction_id": interaction.id, "hcp_id": hcp_id}
    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e), "interaction_id": None}
    finally:
        db.close()


# ── Tool 3: edit_interaction ──────────────────────────────────────────────────

@tool
def edit_interaction(
    interaction_id: int,
    field_updates: str,
) -> dict:
    """
    Edit an existing HCP interaction record in the database.
    field_updates should be a JSON string of key-value pairs to update.
    Allowed fields: hcp_name, interaction_type, date, time, attendees,
    topics_discussed, materials_shared, samples_distributed, sentiment,
    outcomes, follow_up_actions.
    Returns success status and the updated interaction ID.
    """
    from backend.database import SessionLocal
    from backend.models import Interaction

    try:
        updates = json.loads(field_updates)
    except (json.JSONDecodeError, TypeError):
        return {"success": False, "error": "Invalid field_updates JSON", "interaction_id": interaction_id}

    db = SessionLocal()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return {"success": False, "error": f"Interaction {interaction_id} not found", "interaction_id": None}

        allowed_fields = {
            "hcp_name", "interaction_type", "date", "time", "attendees",
            "topics_discussed", "materials_shared", "samples_distributed",
            "sentiment", "outcomes", "follow_up_actions", "follow_up_suggestions",
        }
        for field, value in updates.items():
            if field in allowed_fields:
                setattr(interaction, field, value)

        db.commit()
        db.refresh(interaction)
        return {"success": True, "interaction_id": interaction.id}
    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e), "interaction_id": interaction_id}
    finally:
        db.close()


# ── Tool 4: suggest_follow_ups ────────────────────────────────────────────────

@tool
def suggest_follow_ups(interaction_summary: str) -> list:
    """
    Generate 3 specific, actionable follow-up suggestions for a pharmaceutical
    field rep based on the interaction summary.
    Uses Groq llama-3.3-70b-versatile for richer reasoning and context.
    Returns a list of 3 suggestion strings.
    """
    raw = _groq_chat(
        FOLLOW_UP_SUGGESTER_PROMPT,
        f"Interaction summary:\n{interaction_summary}",
        model=MODEL_LARGE,
    )
    try:
        suggestions = _parse_json_safely(raw)
        if isinstance(suggestions, list):
            return suggestions[:3]
    except (json.JSONDecodeError, ValueError):
        pass

    # Fallback: split by newlines
    lines = [l.strip().lstrip("-•*123. ") for l in raw.splitlines() if l.strip()]
    return lines[:3] if lines else ["Schedule a follow-up meeting", "Share product literature", "Update CRM notes"]


# ── Tool 5: search_hcp ───────────────────────────────────────────────────────

@tool
def search_hcp(query: str) -> list:
    """
    Search the HCP master database for healthcare professionals matching the query.
    Searches by name, specialty, or hospital.
    Returns a list of matching HCP records as dicts.
    """
    from backend.database import SessionLocal
    from backend.models import HCP

    db = SessionLocal()
    try:
        q = f"%{query}%"
        results = db.query(HCP).filter(
            HCP.name.ilike(q) | HCP.specialty.ilike(q) | HCP.hospital.ilike(q)
        ).limit(10).all()
        return [
            {"id": h.id, "name": h.name, "specialty": h.specialty,
             "hospital": h.hospital, "territory": h.territory}
            for h in results
        ]
    finally:
        db.close()


# ── Tool 6: summarize_notes ───────────────────────────────────────────────────

@tool
def summarize_notes(raw_notes: str) -> str:
    """
    Summarize long voice note transcripts or raw text into a structured,
    concise interaction summary suitable for CRM logging.
    Uses Groq gemma2-9b-it for efficient summarization.
    Returns a clean summary string.
    """
    return _groq_chat(
        SUMMARIZE_NOTES_PROMPT,
        f"Text to summarize:\n{raw_notes}",
        model=MODEL_PRIMARY,
    )


# ── Exported tool list ────────────────────────────────────────────────────────
ALL_TOOLS = [
    extract_entities,
    log_interaction,
    edit_interaction,
    suggest_follow_ups,
    search_hcp,
    summarize_notes,
]

"""
CRUD routes for HCP Interactions.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Interaction, HCP
from backend.schemas import InteractionCreate, InteractionOut, InteractionUpdate, HCPOut

router = APIRouter(prefix="/api", tags=["interactions"])


# ── HCP Endpoints ─────────────────────────────────────────────────────────────

@router.get("/hcps/search", response_model=List[HCPOut])
def search_hcps(q: str, db: Session = Depends(get_db)):
    """Search HCPs by name, specialty, or hospital for autocomplete."""
    query_str = f"%{q}%"
    results = db.query(HCP).filter(
        HCP.name.ilike(query_str) |
        HCP.specialty.ilike(query_str) |
        HCP.hospital.ilike(query_str)
    ).limit(10).all()
    return results


@router.get("/hcps", response_model=List[HCPOut])
def list_hcps(db: Session = Depends(get_db)):
    """Return all HCPs."""
    return db.query(HCP).all()


# ── Interaction Endpoints ─────────────────────────────────────────────────────

@router.post("/interactions", response_model=InteractionOut, status_code=201)
def create_interaction(payload: InteractionCreate, db: Session = Depends(get_db)):
    """Create a new interaction from the form (not chat)."""
    # Try to match HCP
    hcp_id = payload.hcp_id
    if not hcp_id and payload.hcp_name:
        hcp = db.query(HCP).filter(
            HCP.name.ilike(f"%{payload.hcp_name.replace('Dr.', '').strip()}%")
        ).first()
        if hcp:
            hcp_id = hcp.id

    interaction = Interaction(
        hcp_id=hcp_id,
        **payload.model_dump(exclude={"hcp_id"}),
    )
    interaction.hcp_id = hcp_id
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction


@router.get("/interactions", response_model=List[InteractionOut])
def list_interactions(
    skip: int = 0,
    limit: int = 50,
    hcp_name: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """List all interactions, optionally filtered by HCP name."""
    q = db.query(Interaction)
    if hcp_name:
        q = q.filter(Interaction.hcp_name.ilike(f"%{hcp_name}%"))
    return q.order_by(Interaction.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/interactions/{interaction_id}", response_model=InteractionOut)
def get_interaction(interaction_id: int, db: Session = Depends(get_db)):
    """Get a single interaction by ID."""
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return interaction


@router.put("/interactions/{interaction_id}", response_model=InteractionOut)
def update_interaction(
    interaction_id: int,
    payload: InteractionUpdate,
    db: Session = Depends(get_db),
):
    """Update an existing interaction."""
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    update_data = payload.model_dump(exclude_none=True)
    for field, value in update_data.items():
        setattr(interaction, field, value)

    db.commit()
    db.refresh(interaction)
    return interaction


@router.delete("/interactions/{interaction_id}", status_code=204)
def delete_interaction(interaction_id: int, db: Session = Depends(get_db)):
    """Delete an interaction."""
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    db.delete(interaction)
    db.commit()

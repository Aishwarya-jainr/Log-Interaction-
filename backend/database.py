"""
SQLite database setup with SQLAlchemy.
Creates all tables on startup.
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./crm.db")

# SQLite-specific connect_args for thread safety with FastAPI
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """FastAPI dependency to get a DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables and seed initial HCP data."""
    from backend.models import HCP, Interaction  # noqa: F401 – trigger table creation
    Base.metadata.create_all(bind=engine)
    _seed_hcps()


def _seed_hcps():
    """Insert sample HCPs if the table is empty."""
    db = SessionLocal()
    try:
        from backend.models import HCP
        if db.query(HCP).count() == 0:
            sample_hcps = [
                HCP(name="Dr. Anjali Sharma", specialty="Oncology", hospital="Apollo Hospital", territory="North Delhi"),
                HCP(name="Dr. Rajiv Mehta", specialty="Cardiology", hospital="Fortis Escorts", territory="South Delhi"),
                HCP(name="Dr. Priya Nair", specialty="Neurology", hospital="AIIMS", territory="Central Delhi"),
                HCP(name="Dr. Suresh Patel", specialty="Oncology", hospital="Tata Memorial", territory="Mumbai"),
                HCP(name="Dr. Smith", specialty="General Medicine", hospital="City Clinic", territory="Bangalore"),
                HCP(name="Dr. Kavitha Rao", specialty="Hematology", hospital="Manipal Hospital", territory="Bangalore"),
                HCP(name="Dr. Arjun Kapoor", specialty="Oncology", hospital="Max Hospital", territory="Gurgaon"),
            ]
            db.add_all(sample_hcps)
            db.commit()
    finally:
        db.close()

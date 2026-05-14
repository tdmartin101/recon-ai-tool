"""Wayback Machine runner - stub implementation."""
from sqlalchemy.orm import Session
from app.db.models import Job

def run_wayback(db: Session, job: Job, artifact_dir: str) -> dict:
    """Run Wayback Machine analysis."""
    return {
        "stdout": "Wayback module stub - implement full functionality",
        "stderr": "",
        "execution_info": {"status": "stub"},
        "tool_info": {"tool_name": "wayback_api"},
        "entities_created": 0,
        "relationships_created": 0,
        "findings_created": 0
    }

"""Shodan runner - stub implementation."""
from sqlalchemy.orm import Session
from app.db.models import Job

def run_shodan(db: Session, job: Job, artifact_dir: str) -> dict:
    """Run Shodan search."""
    return {
        "stdout": "Shodan module stub - implement full functionality",
        "stderr": "",
        "execution_info": {"status": "stub"},
        "tool_info": {"tool_name": "shodan_api"},
        "entities_created": 0,
        "relationships_created": 0,
        "findings_created": 0
    }

"""Wireless import runner - stub implementation."""
from sqlalchemy.orm import Session
from app.db.models import Job

def run_wireless_import(db: Session, job: Job, artifact_dir: str) -> dict:
    """Run wireless scan import."""
    return {
        "stdout": "Wireless import module stub - implement full functionality",
        "stderr": "",
        "execution_info": {"status": "stub"},
        "tool_info": {"tool_name": "kismet"},
        "entities_created": 0,
        "relationships_created": 0,
        "findings_created": 0
    }

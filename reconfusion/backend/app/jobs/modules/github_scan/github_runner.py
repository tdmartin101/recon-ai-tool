"""GitHub scanner runner - stub implementation."""
from sqlalchemy.orm import Session
from app.db.models import Job

def run_github_scan(db: Session, job: Job, artifact_dir: str) -> dict:
    """Run GitHub repository scanner."""
    return {
        "stdout": "GitHub scan module stub - implement full functionality",
        "stderr": "",
        "execution_info": {"status": "stub"},
        "tool_info": {"tool_name": "github_api"},
        "entities_created": 0,
        "relationships_created": 0,
        "findings_created": 0
    }

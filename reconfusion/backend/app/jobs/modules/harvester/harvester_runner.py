"""theHarvester runner - stub implementation."""
from sqlalchemy.orm import Session
from app.db.models import Job

def run_harvester(db: Session, job: Job, artifact_dir: str) -> dict:
    """Run theHarvester."""
    return {
        "stdout": "theHarvester module stub - implement full functionality",
        "stderr": "",
        "execution_info": {"status": "stub"},
        "tool_info": {"tool_name": "theHarvester"},
        "entities_created": 0,
        "relationships_created": 0,
        "findings_created": 0
    }

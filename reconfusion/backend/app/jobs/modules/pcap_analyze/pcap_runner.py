"""PCAP analysis runner - stub implementation."""
from sqlalchemy.orm import Session
from app.db.models import Job

def run_pcap_analyze(db: Session, job: Job, artifact_dir: str) -> dict:
    """Run PCAP analysis."""
    return {
        "stdout": "PCAP analysis module stub - implement full functionality",
        "stderr": "",
        "execution_info": {"status": "stub"},
        "tool_info": {"tool_name": "tshark"},
        "entities_created": 0,
        "relationships_created": 0,
        "findings_created": 0
    }

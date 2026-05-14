"""JSON bundle export."""
import os
import json
from sqlalchemy.orm import Session
from datetime import datetime

from app.db.models import Workspace, Job, Finding, Entity, EntityRelationship, Artifact, AuditLog
from app.config import settings


async def generate_json_bundle(db: Session, workspace_id: str, include_raw_data: bool = False) -> str:
    """
    Generate JSON bundle export.
    
    Args:
        db: Database session
        workspace_id: Workspace ID
        include_raw_data: Whether to include raw job outputs
        
    Returns:
        Path to generated JSON file
    """
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    if not workspace:
        raise ValueError(f"Workspace {workspace_id} not found")
    
    # Create reports directory
    reports_dir = os.path.join(settings.ARTIFACTS_PATH, workspace_id, "reports")
    os.makedirs(reports_dir, exist_ok=True)
    
    bundle_path = os.path.join(reports_dir, f"{workspace_id}_bundle.json")
    
    # Collect data
    jobs = db.query(Job).filter(Job.workspace_id == workspace_id).all()
    findings = db.query(Finding).filter(Finding.workspace_id == workspace_id).all()
    entities = db.query(Entity).filter(Entity.workspace_id == workspace_id).all()
    relationships = db.query(EntityRelationship).filter(EntityRelationship.workspace_id == workspace_id).all()
    audit_logs = db.query(AuditLog).filter(AuditLog.workspace_id == workspace_id).all()
    
    # Build bundle
    bundle = {
        "workspace": {
            "id": workspace.id,
            "name": workspace.name,
            "domains": workspace.domains,
            "ips": workspace.ips,
            "cidrs": workspace.cidrs,
            "org_name": workspace.org_name,
            "notes": workspace.notes,
            "authorization_timestamp": workspace.authorization_timestamp.isoformat() if workspace.authorization_timestamp else None,
            "authorization_note": workspace.authorization_note,
            "created_at": workspace.created_at.isoformat(),
            "updated_at": workspace.updated_at.isoformat()
        },
        "jobs": [
            {
                "id": job.id,
                "module_id": job.module_id,
                "status": job.status.value,
                "config": job.config,
                "tool_info": job.tool_info,
                "execution_info": job.execution_info,
                "started_at": job.started_at.isoformat() if job.started_at else None,
                "ended_at": job.ended_at.isoformat() if job.ended_at else None,
                "created_at": job.created_at.isoformat(),
                "entities_created": job.entities_created,
                "relationships_created": job.relationships_created,
                "findings_created": job.findings_created
            }
            for job in jobs
        ],
        "entities": [
            {
                "id": entity.id,
                "type": entity.type,
                "value": entity.value,
                "attributes": entity.attributes,
                "source_job_id": entity.source_job_id,
                "confidence": entity.confidence,
                "created_at": entity.created_at.isoformat()
            }
            for entity in entities
        ],
        "relationships": [
            {
                "id": rel.id,
                "type": rel.type,
                "from_entity_id": rel.from_entity_id,
                "to_entity_id": rel.to_entity_id,
                "attributes": rel.attributes,
                "confidence": rel.confidence,
                "created_at": rel.created_at.isoformat()
            }
            for rel in relationships
        ],
        "findings": [
            {
                "id": finding.id,
                "job_id": finding.job_id,
                "category": finding.category,
                "severity": finding.severity.value,
                "title": finding.title,
                "description": finding.description,
                "evidence_refs": finding.evidence_refs,
                "user_notes": finding.user_notes,
                "attributes": finding.attributes,
                "created_at": finding.created_at.isoformat()
            }
            for finding in findings
        ],
        "audit_log": [
            {
                "id": log.id,
                "timestamp": log.timestamp.isoformat(),
                "action": log.action,
                "details": log.details
            }
            for log in audit_logs
        ],
        "metadata": {
            "generated_at": datetime.utcnow().isoformat(),
            "version": "1.0.0"
        }
    }
    
    # Write bundle
    with open(bundle_path, 'w', encoding='utf-8') as f:
        json.dump(bundle, f, indent=2)
    
    return bundle_path

"""Markdown report generation."""
import os
from sqlalchemy.orm import Session
from datetime import datetime

from app.db.models import Workspace, Job, Finding, Entity
from app.config import settings


async def generate_markdown_report(db: Session, workspace_id: str, include_artifacts: bool = True) -> str:
    """
    Generate Markdown report for a workspace.
    
    Args:
        db: Database session
        workspace_id: Workspace ID
        include_artifacts: Whether to include artifact references
        
    Returns:
        Path to generated report
    """
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    if not workspace:
        raise ValueError(f"Workspace {workspace_id} not found")
    
    # Create reports directory
    reports_dir = os.path.join(settings.ARTIFACTS_PATH, workspace_id, "reports")
    os.makedirs(reports_dir, exist_ok=True)
    
    report_path = os.path.join(reports_dir, f"{workspace_id}_report.md")
    
    # Get data
    jobs = db.query(Job).filter(Job.workspace_id == workspace_id).all()
    findings = db.query(Finding).filter(Finding.workspace_id == workspace_id).all()
    entities = db.query(Entity).filter(Entity.workspace_id == workspace_id).all()
    
    # Generate report
    with open(report_path, 'w', encoding='utf-8') as f:
        # Title
        f.write(f"# Reconnaissance Report: {workspace.name}\n\n")
        f.write(f"**Generated:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}\\n\\n")
        
        # Target Information
        f.write("## Target Information\n\n")
        f.write(f"**Organization:** {workspace.org_name or 'N/A'}\\n\n")
        f.write(f"**Domains:** {', '.join(workspace.domains) if workspace.domains else 'None'}\\n\n")
        f.write(f"**IPs/CIDRs:** {', '.join(workspace.ips) if workspace.ips else 'None'}\\n\n")
        
        # Authorization
        f.write("## Authorization\n\n")
        if workspace.authorization_timestamp:
            f.write(f"✅ **Authorized on:** {workspace.authorization_timestamp.strftime('%Y-%m-%d %H:%M:%S')}\\n\n")
            if workspace.authorization_note:
                f.write(f"**Note:** {workspace.authorization_note}\\n\n")
        else:
            f.write("⚠️ **Not authorized**\\n\n")
        
        # Methodology
        f.write("## Methodology\n\n")
        f.write(f"Total jobs executed: {len(jobs)}\\n\n")
        for job in jobs:
            f.write(f"- **{job.module_id}** - {job.status} - {job.created_at.strftime('%Y-%m-%d %H:%M')}\\n")
        f.write("\n")
        
        # Summary
        f.write("## Summary\n\n")
        f.write(f"- **Entities discovered:** {len(entities)}\\n")
        f.write(f"- **Findings:** {len(findings)}\\n\n")
        
        # Findings
        if findings:
            f.write("## Findings\n\n")
            for finding in findings:
                f.write(f"### {finding.title}\n\n")
                f.write(f"**Category:** {finding.category} | **Severity:** {finding.severity.value}\\n\n")
                if finding.description:
                    f.write(f"{finding.description}\\n\n")
                if finding.user_notes:
                    f.write(f"**Notes:** {finding.user_notes}\\n\n")
                f.write("---\n\n")
        
        # Entities
        f.write("## Discovered Entities\n\n")
        entity_types = {}
        for entity in entities:
            if entity.type not in entity_types:
                entity_types[entity.type] = []
            entity_types[entity.type].append(entity.value)
        
        for entity_type, values in entity_types.items():
            f.write(f"### {entity_type}s ({len(values)})\n\n")
            for value in values[:20]:  # Limit to first 20
                f.write(f"- {value}\\n")
            if len(values) > 20:
                f.write(f"- ... and {len(values) - 20} more\\n")
            f.write("\n")
    
    return report_path

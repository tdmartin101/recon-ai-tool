"""Nikto web vulnerability scanner - real implementation."""
import os
import re
import uuid
from sqlalchemy.orm import Session

from app.db.models import Job, Entity, Finding, Severity
from app.jobs.runners.docker_runner import DockerRunner


def run_nikto(db: Session, job: Job, artifact_dir: str) -> dict:
    """
    Run Nikto web server scanner and parse results.
    
    Args:
        db: Database session
        job: Job instance
        artifact_dir: Directory for artifacts
        
    Returns:
        Result dictionary
    """
    config = job.config
    targets = config.get("targets", [])
    
    if not targets:
        return {
            "success": False,
            "stderr": "No targets specified",
            "execution_info": {"error": "No targets"},
            "tool_info": {},
            "entities_created": 0,
            "relationships_created": 0,
            "findings_created": 0
        }
    
    entities_created = 0
    findings_created = 0
    all_stdout = []
    commands_run = []
    
    for target in targets:
        # Ensure target has protocol
        if not target.startswith(('http://', 'https://')):
            target = f"http://{target}"
        
        output_file = f"/work/nikto_{target.replace('://', '_').replace('/', '_')}.txt"
        
        # Nikto command: -h for host, -output for file, -Format txt
        command = f"-h {target} -output {output_file} -Format txt -Tuning x 1 2 3 4 5 6 7 8 9 a b c"
        
        # Run Nikto in Docker
        runner = DockerRunner()
        volumes = runner.build_volume_mapping(artifact_dir, "/work", "rw")
        commands_run.append(command)
        
        result = runner.run_tool(
            image="securecodebox/nikto:latest",
            command=command,
            volumes=volumes,
            detach=True,
            remove=False
        )
        
        all_stdout.append(result.get("stdout", ""))
        
        # Parse results
        output_path = os.path.join(artifact_dir, os.path.basename(output_file))
        if os.path.exists(output_path):
            parsed = parse_nikto_output(db, job.workspace_id, job.id, target, output_path)
            entities_created += parsed['entities']
            findings_created += parsed['findings']
    
    db.commit()
    
    return {
        "stdout": "\n".join(all_stdout),
        "stderr": result.get("stderr", ""),
        "execution_info": {
            "targets_count": len(targets),
            "command": "; ".join(commands_run) if commands_run else "nikto"
        },
        "tool_info": {
            "tool_name": "nikto",
            "container_image": "securecodebox/nikto:latest"
        },
        "entities_created": entities_created,
        "relationships_created": 0,
        "findings_created": findings_created
    }


def parse_nikto_output(db: Session, workspace_id: str, job_id: str, target: str, output_path: str) -> dict:
    """
    Parse Nikto output and create findings.
    
    Returns:
        Dict with counts of entities and findings created
    """
    entities_created = 0
    findings_created = 0
    
    try:
        with open(output_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        # Create web endpoint entity
        entity = Entity(
            id=f"entity_{uuid.uuid4().hex[:16]}",
            workspace_id=workspace_id,
            value=target,
            type="web_endpoint",
            attributes={"scanned_by": "nikto"}
        )
        db.add(entity)
        db.flush()
        entities_created += 1
        
        # Parse findings - Nikto uses + for findings
        finding_pattern = r'\+ ([^\n]+)'
        findings = re.findall(finding_pattern, content)
        
        # Also look for OSVDB references (vulnerability IDs)
        osvdb_pattern = r'OSVDB-(\d+)'
        
        for finding_text in findings:
            # Skip informational lines
            if any(skip in finding_text.lower() for skip in ['target ip:', 'start time:', 'server:', 'retrieved x-']):
                continue
            
            # Determine severity based on keywords
            severity = Severity.LOW
            if any(word in finding_text.lower() for word in ['vulnerable', 'exploit', 'critical', 'authentication', 'admin', 'default']):
                severity = Severity.HIGH
            elif any(word in finding_text.lower() for word in ['outdated', 'disclosure', 'misconfiguration', 'allowed']):
                severity = Severity.MEDIUM
            
            # Extract OSVDB IDs
            osvdb_ids = re.findall(osvdb_pattern, finding_text)
            
            # Create finding
            finding = Finding(
                id=f"finding_{uuid.uuid4().hex[:16]}",
                workspace_id=workspace_id,
                job_id=job_id,
                category="Web",
                title=f"Web Vulnerability: {finding_text[:100]}",
                description=finding_text,
                severity=severity,
                attributes={
                    "target": target,
                    "osvdb_ids": osvdb_ids if osvdb_ids else [],
                    "full_text": finding_text,
                    "source": "nikto"
                }
            )
            db.add(finding)
            findings_created += 1
        
    except Exception as e:
        print(f"Error parsing Nikto output: {e}")
    
    return {"entities": entities_created, "findings": findings_created}

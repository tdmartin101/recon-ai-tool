"""Gobuster directory brute force - real implementation using Python requests."""
import uuid
import requests
from urllib.parse import urljoin
from sqlalchemy.orm import Session

from app.db.models import Job, Entity, Finding, Severity


# Common directory/file wordlist (subset for speed)
COMMON_PATHS = [
    "admin", "login", "administrator", "wp-admin", "phpmyadmin",
    "backup", "backups", "config", "configuration", "test", "dev",
    "staging", "api", "assets", "images", "css", "js", "uploads",
    ".git", ".env", ".htaccess", "robots.txt", "sitemap.xml",
    "database.sql", "db.sql", "dump.sql", "backup.zip",
    "index.php", "index.html", "default.asp", "default.aspx",
    "private", "internal", "confidential", "secret",
    "dashboard", "panel", "console", "manage", "management"
]


def run_gobuster(db: Session, job: Job, artifact_dir: str) -> dict:
    """
    Run directory brute force scanner.
    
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
    all_results = []
    
    for target in targets:
        # Ensure target has protocol
        if not target.startswith(('http://', 'https://')):
            target = f"http://{target}"
        
        # Run directory brute force
        results = bruteforce_directories(target)
        all_results.append(results)
        
        # Parse results and create entities/findings
        parsed = parse_gobuster_results(db, job.workspace_id, job.id, target, results)
        entities_created += parsed['entities']
        findings_created += parsed['findings']
    
    db.commit()
    
    total_found = sum(len(r['discovered']) for r in all_results)
    
    return {
        "stdout": f"Directory brute force completed. Found {total_found} accessible paths.",
        "stderr": "",
        "execution_info": {
            "targets_count": len(targets),
            "paths_tested": len(COMMON_PATHS) * len(targets),
            "paths_found": total_found,
            "command": f"dir_bruteforce paths={len(COMMON_PATHS)} timeout=5s"
        },
        "tool_info": {
            "tool_name": "directory_brute_force",
            "method": "Python requests"
        },
        "entities_created": entities_created,
        "relationships_created": 0,
        "findings_created": findings_created
    }


def bruteforce_directories(target: str) -> dict:
    """
    Brute force common directories and files.
    
    Returns:
        Dict with discovered paths and their status codes
    """
    discovered = []
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'ReconFusion/1.0 (Educational Purpose)'
    })
    
    found_status_codes = {200, 204, 301, 302, 307, 308, 401, 403}

    for path in COMMON_PATHS:
        try:
            url = urljoin(target, path)
            response = session.get(url, timeout=5, allow_redirects=False)
            
            # Treat auth/forbidden as discovered too (common in directory enumeration).
            if response.status_code in found_status_codes:
                discovered.append({
                    "path": path,
                    "url": url,
                    "status_code": response.status_code
                })
        except:
            pass  # Skip errors, continue scanning
    
    return {"discovered": discovered, "tested": len(COMMON_PATHS)}


def parse_gobuster_results(db: Session, workspace_id: str, job_id: str, target: str, results: dict) -> dict:
    """
    Parse brute force results and create findings.
    
    Returns:
        Dict with counts of entities and findings created
    """
    entities_created = 0
    findings_created = 0
    discovered_paths = results["discovered"]
    
    try:
        for item in discovered_paths:
            path = item['path']
            full_url = item['url']
            status_code = item['status_code']
            
            # Create entity for discovered endpoint
            entity = Entity(
                id=f"entity_{uuid.uuid4().hex[:16]}",
                workspace_id=workspace_id,
                value=full_url,
                type="web_endpoint",
                attributes={
                    "status_code": status_code,
                    "path": path,
                    "discovered_by": "gobuster"
                }
            )
            db.add(entity)
            entities_created += 1
            
            # Create finding for interesting paths
            if status_code in (200, 401, 403) and any(keyword in path.lower() for keyword in [
                'admin', 'login', 'config', 'backup', 'test', 'dev', 
                'staging', 'api', 'private', 'internal', 'dashboard', 'panel'
            ]):
                finding = Finding(
                    id=f"finding_{uuid.uuid4().hex[:16]}",
                    workspace_id=workspace_id,
                    job_id=job_id,
                    category="Web",
                    title=f"Interesting Path Discovered: {path}",
                    description=f"Directory brute force discovered an interesting path at {full_url} (Status: {status_code})",
                    severity=Severity.MEDIUM,
                    attributes={
                        "url": full_url,
                        "status_code": status_code,
                        "path": path,
                        "source": "gobuster"
                    }
                )
                db.add(finding)
                findings_created += 1
            
            # High severity for exposed sensitive files
            elif status_code == 200 and any(keyword in path.lower() for keyword in [
                '.git', '.env', '.sql', 'database', 'dump', 'backup.zip'
            ]):
                finding = Finding(
                    id=f"finding_{uuid.uuid4().hex[:16]}",
                    workspace_id=workspace_id,
                    job_id=job_id,
                    category="Web",
                    title=f"CRITICAL: Exposed Sensitive Path: {path}",
                    description=f"Potentially sensitive file or directory exposed at {full_url}",
                    severity=Severity.CRITICAL,
                    attributes={
                        "url": full_url,
                        "status_code": status_code,
                        "path": path,
                        "source": "gobuster",
                        "attack_vectors": [
                            "Information disclosure",
                            "Potential credential exposure",
                            "Source code disclosure"
                        ]
                    }
                )
                db.add(finding)
                findings_created += 1
        
        # Create summary finding if paths were found
        if discovered_paths:
            summary = Finding(
                id=f"finding_{uuid.uuid4().hex[:16]}",
                workspace_id=workspace_id,
                job_id=job_id,
                category="Web",
                title=f"Directory Enumeration: {len(discovered_paths)} paths discovered",
                description=f"Directory brute force found {len(discovered_paths)} accessible paths on {target}",
                severity=Severity.INFO,
                attributes={
                    "target": target,
                    "paths_found": len(discovered_paths),
                    "paths": [p['url'] for p in discovered_paths[:20]],  # First 20
                    "discovered_paths": discovered_paths[:30],
                    "source": "gobuster"
                }
            )
            db.add(summary)
            findings_created += 1
        
    except Exception as e:
        print(f"Error parsing Gobuster results: {e}")
    
    return {"entities": entities_created, "findings": findings_created}

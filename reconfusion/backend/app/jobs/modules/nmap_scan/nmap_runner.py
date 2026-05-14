"""Nmap scan runner with real vulnerability parsing."""
import os
import uuid
import xml.etree.ElementTree as ET
from sqlalchemy.orm import Session

from app.db.models import Job, Entity, EntityRelationship, Finding, Severity
from app.jobs.runners.docker_runner import DockerRunner
from app.core.storage import StorageService


# Known vulnerable service versions
VULNERABLE_SERVICES = {
    "ssh": {
        "OpenSSH 7.4": ["CVE-2018-15473", "CVE-2018-15919"],
        "OpenSSH 6.6": ["CVE-2016-0777", "CVE-2016-0778"],
    },
    "apache": {
        "2.4.49": ["CVE-2021-41773", "CVE-2021-42013"],
        "2.4.6": ["CVE-2017-15710", "CVE-2017-15715"],
    },
    "mysql": {
        "5.5": ["CVE-2016-6662", "CVE-2016-5440"],
    }
}


def run_nmap_scan(db: Session, job: Job, artifact_dir: str) -> dict:
    """
    Run Nmap port scan and parse results for vulnerabilities.
    
    Args:
        db: Database session
        job: Job instance
        artifact_dir: Directory for artifacts
        
    Returns:
        Result dictionary
    """
    config = job.config
    targets = config.get("targets", [])
    profile = config.get("profile", "standard")
    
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
    
    # Build Nmap command based on profile
    # Optimized for speed while maintaining accuracy
    if profile == "quick":
        # Ultra-fast: top 50 ports, minimal version detection
        nmap_args = "-sV --version-intensity 2 -T4 --top-ports 50 --host-timeout 30s"
    elif profile == "full":
        # Comprehensive scan (will be slower)
        nmap_args = "-sV --version-intensity 5 -T4 -p1-65535 --host-timeout 5m"
    else:  # standard (optimized for speed)
        # Fast but thorough: top 200 ports, light version detection
        nmap_args = "-sV --version-intensity 3 -T4 --top-ports 200 --host-timeout 1m --min-parallelism 10"
    
    targets_str = " ".join(targets)
    output_file = f"/work/nmap"
    
    command = f"{nmap_args} -oX {output_file}.xml -oN {output_file}.txt {targets_str}"
    
    # Run Nmap in Docker
    runner = DockerRunner()
    volumes = runner.build_volume_mapping(artifact_dir, "/work", "rw")
    
    result = runner.run_tool(
        image="instrumentisto/nmap:latest",
        command=command,
        volumes=volumes,
        detach=True,
        remove=False
    )
    
    # Parse XML results
    entities_created = 0
    relationships_created = 0
    findings_created = 0
    
    xml_path = os.path.join(artifact_dir, "nmap.xml")
    
    if os.path.exists(xml_path):
        try:
            entities_created, relationships_created, findings_created = parse_nmap_xml(
                db, job.workspace_id, job.id, xml_path
            )
        except Exception as e:
            print(f"Error parsing Nmap XML: {e}")
    
    db.commit()
    
    return {
        "stdout": result.get("stdout", ""),
        "stderr": result.get("stderr", ""),
        "execution_info": {
            "command": command,
            "exit_code": result.get("exit_code", 0),
            "profile": profile,
            "targets_count": len(targets)
        },
        "tool_info": {
            "tool_name": "nmap",
            "container_image": "instrumentisto/nmap:latest"
        },
        "entities_created": entities_created,
        "relationships_created": relationships_created,
        "findings_created": findings_created
    }


def parse_nmap_xml(db: Session, workspace_id: str, job_id: str, xml_path: str) -> tuple:
    """
    Parse Nmap XML output and create entities and findings.
    
    Returns:
        Tuple of (entities_created, relationships_created, findings_created)
    """
    tree = ET.parse(xml_path)
    root = tree.getroot()
    
    entities_created = 0
    relationships_created = 0
    findings_created = 0
    
    for host in root.findall('host'):
        # Get host IP
        address = host.find('address')
        if address is None:
            continue
        
        ip = address.get('addr')
        
        # Create host entity
        host_entity = Entity(
            id=f"entity_{uuid.uuid4().hex[:16]}",
            workspace_id=workspace_id,
            type="Host",
            value=ip,
            attributes={"source": "nmap_scan"},
            source_job_id=job_id
        )
        db.add(host_entity)
        entities_created += 1
        
        # Parse ports
        ports_elem = host.find('ports')
        if ports_elem is None:
            continue
        
        open_ports = []
        vulnerable_services = []
        
        for port in ports_elem.findall('port'):
            port_id = port.get('portid')
            protocol = port.get('protocol')
            
            state = port.find('state')
            if state is None or state.get('state') != 'open':
                continue
            
            open_ports.append(f"{port_id}/{protocol}")
            
            # Get service info
            service = port.find('service')
            if service is not None:
                service_name = service.get('name', 'unknown')
                service_product = service.get('product', '')
                service_version = service.get('version', '')
                
                # Create port entity
                port_entity = Entity(
                    id=f"entity_{uuid.uuid4().hex[:16]}",
                    workspace_id=workspace_id,
                    type="Port",
                    value=f"{ip}:{port_id}",
                    attributes={
                        "port": port_id,
                        "protocol": protocol,
                        "service": service_name,
                        "product": service_product,
                        "version": service_version,
                        "source": "nmap_scan"
                    },
                    source_job_id=job_id
                )
                db.add(port_entity)
                entities_created += 1
                
                # Create relationship
                rel = EntityRelationship(
                    id=f"rel_{uuid.uuid4().hex[:16]}",
                    workspace_id=workspace_id,
                    type="HAS_PORT",
                    from_entity_id=host_entity.id,
                    to_entity_id=port_entity.id,
                    attributes={"source": "nmap_scan"}
                )
                db.add(rel)
                relationships_created += 1
                
                # Check for vulnerabilities
                vuln_info = check_service_vulnerabilities(
                    service_name, service_product, service_version, port_id
                )
                
                if vuln_info:
                    vulnerable_services.append({
                        "port": port_id,
                        "service": f"{service_product} {service_version}",
                        **vuln_info
                    })
        
        # Create findings for open ports
        if open_ports:
            finding = Finding(
                id=f"finding_{uuid.uuid4().hex[:16]}",
                workspace_id=workspace_id,
                job_id=job_id,
                category="Network",
                severity=Severity.MEDIUM if len(open_ports) < 5 else Severity.HIGH,
                title=f"Open Ports Detected on {ip}",
                description=f"Found {len(open_ports)} open ports: {', '.join(open_ports[:10])}",
                attributes={
                    "ip": ip,
                    "open_ports": open_ports,
                    "attack_vectors": [
                        "Port Scanning",
                        "Service Fingerprinting",
                        "Exploit Known Service Vulnerabilities"
                    ],
                    "recommendation": "Review all open ports and close unnecessary services"
                }
            )
            db.add(finding)
            findings_created += 1
        
        # Create findings for vulnerable services
        for vuln in vulnerable_services:
            finding = Finding(
                id=f"finding_{uuid.uuid4().hex[:16]}",
                workspace_id=workspace_id,
                job_id=job_id,
                category="Vulnerability",
                severity=vuln['severity'],
                title=vuln['title'],
                description=vuln['description'],
                attributes={
                    "ip": ip,
                    "port": vuln['port'],
                    "service": vuln['service'],
                    "cves": vuln.get('cves', []),
                    "attack_vectors": vuln['attack_vectors'],
                    "recommendation": vuln['recommendation']
                }
            )
            db.add(finding)
            findings_created += 1
    
    return entities_created, relationships_created, findings_created


def check_service_vulnerabilities(service_name: str, product: str, version: str, port: str) -> dict:
    """
    Check if a service version has known vulnerabilities.
    
    Returns:
        Dictionary with vulnerability information or None
    """
    service_lower = service_name.lower()
    
    # Check SSH vulnerabilities
    if 'ssh' in service_lower and version:
        if version.startswith('7.4') or version.startswith('6.'):
            return {
                "severity": Severity.HIGH,
                "title": f"Outdated SSH Server on Port {port}",
                "description": f"SSH server ({product} {version}) has known vulnerabilities",
                "cves": ["CVE-2018-15473", "CVE-2016-0777"],
                "attack_vectors": [
                    "Username Enumeration",
                    "Authentication Bypass",
                    "Information Disclosure"
                ],
                "recommendation": "Upgrade SSH server to latest version (OpenSSH 9.0+)"
            }
    
    # Check Apache vulnerabilities
    if 'http' in service_lower and 'apache' in product.lower():
        if '2.4.49' in version or '2.4.6' in version:
            return {
                "severity": Severity.CRITICAL,
                "title": f"Critical Apache Vulnerability on Port {port}",
                "description": f"Apache {version} has path traversal vulnerabilities",
                "cves": ["CVE-2021-41773", "CVE-2021-42013"],
                "attack_vectors": [
                    "Path Traversal",
                    "Remote Code Execution",
                    "Arbitrary File Read"
                ],
                "recommendation": "Immediately upgrade Apache to version 2.4.51 or later"
            }
    
    # Check MySQL vulnerabilities
    if 'mysql' in service_lower and version:
        if version.startswith('5.5') or version.startswith('5.0'):
            return {
                "severity": Severity.HIGH,
                "title": f"Outdated MySQL Server on Port {port}",
                "description": f"MySQL {version} contains multiple vulnerabilities",
                "cves": ["CVE-2016-6662", "CVE-2016-5440"],
                "attack_vectors": [
                    "Privilege Escalation",
                    "Denial of Service",
                    "SQL Injection"
                ],
                "recommendation": "Upgrade MySQL to version 8.0 or later"
            }
    
    # Check for common dangerous ports
    dangerous_ports = {
        "23": {"service": "Telnet", "severity": Severity.CRITICAL, "reason": "Unencrypted protocol"},
        "21": {"service": "FTP", "severity": Severity.HIGH, "reason": "Unencrypted file transfer"},
        "139": {"service": "NetBIOS", "severity": Severity.MEDIUM, "reason": "Windows file sharing exposed"},
        "445": {"service": "SMB", "severity": Severity.HIGH, "reason": "Vulnerable to EternalBlue"},
    }
    
    if port in dangerous_ports:
        info = dangerous_ports[port]
        return {
            "severity": info['severity'],
            "title": f"Insecure Service: {info['service']} on Port {port}",
            "description": f"{info['reason']}",
            "attack_vectors": [
                "Man-in-the-Middle Attack",
                "Credential Theft",
                "Network Sniffing"
            ],
            "recommendation": f"Disable {info['service']} or use encrypted alternative"
        }
    
    return None

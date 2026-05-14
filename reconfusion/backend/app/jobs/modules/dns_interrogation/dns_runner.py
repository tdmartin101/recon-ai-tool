"""DNS interrogation runner with real parsing."""
import dns.resolver
import uuid
import json
from sqlalchemy.orm import Session

from app.db.models import Job, Entity, EntityRelationship, Finding, Severity
from app.core.storage import StorageService


def run_dns_interrogation(db: Session, job: Job, artifact_dir: str) -> dict:
    """
    Run DNS interrogation and parse real results.
    
    Args:
        db: Database session
        job: Job instance
        artifact_dir: Directory for artifacts
        
    Returns:
        Result dictionary
    """
    config = job.config
    targets = config.get("targets", [])
    record_types = config.get("record_types", ["A", "AAAA", "MX", "TXT", "NS"])
    
    results = []
    entities_created = 0
    relationships_created = 0
    findings_created = 0
    
    # Configure resolver with fast timeouts
    resolver = dns.resolver.Resolver()
    resolver.timeout = 2  # 2 seconds per query
    resolver.lifetime = 5  # 5 seconds total per domain
    
    for domain in targets:
        domain_results = {"domain": domain, "records": {}}
        
        # Create domain entity
        domain_entity = Entity(
            id=f"entity_{uuid.uuid4().hex[:16]}",
            workspace_id=job.workspace_id,
            type="Domain",
            value=domain,
            attributes={"source": "dns_interrogation"},
            source_job_id=job.id
        )
        db.add(domain_entity)
        entities_created += 1
        
        a_records = []
        mx_records = []
        txt_records = []
        exposed_info = []
        
        for record_type in record_types:
            try:
                answers = resolver.resolve(domain, record_type)
                records = [str(rdata) for rdata in answers]
                domain_results["records"][record_type] = records
                
                # Create entities for A records
                if record_type == "A":
                    a_records = records
                    for ip in records:
                        ip_entity = Entity(
                            id=f"entity_{uuid.uuid4().hex[:16]}",
                            workspace_id=job.workspace_id,
                            type="IP",
                            value=ip,
                            attributes={"source": "dns", "domain": domain},
                            source_job_id=job.id
                        )
                        db.add(ip_entity)
                        entities_created += 1
                        
                        # Create relationship
                        rel = EntityRelationship(
                            id=f"rel_{uuid.uuid4().hex[:16]}",
                            workspace_id=job.workspace_id,
                            type="RESOLVES_TO",
                            from_entity_id=domain_entity.id,
                            to_entity_id=ip_entity.id,
                            attributes={"record_type": "A"}
                        )
                        db.add(rel)
                        relationships_created += 1
                
                # Track MX records
                elif record_type == "MX":
                    mx_records = records
                
                # Check TXT records for exposed information
                elif record_type == "TXT":
                    txt_records = records
                    for txt in records:
                        txt_lower = txt.lower()
                        if any(keyword in txt_lower for keyword in ['spf', 'dkim', 'dmarc', 'v=spf1']):
                            exposed_info.append(f"Email configuration: {txt[:100]}")
                        if 'google-site-verification' in txt_lower or 'facebook-domain-verification' in txt_lower:
                            exposed_info.append(f"Site verification: {txt[:100]}")
                        
            except dns.resolver.NXDOMAIN:
                domain_results["records"][record_type] = "Domain does not exist"
            except dns.resolver.NoAnswer:
                domain_results["records"][record_type] = "No records found"
            except Exception as e:
                domain_results["records"][record_type] = f"Error: {str(e)}"
        
        results.append(domain_results)
        
        # Create finding for DNS information disclosure
        if a_records or mx_records or exposed_info:
            description_parts = []
            if a_records:
                description_parts.append(f"Resolved to {len(a_records)} IP address(es)")
            if mx_records:
                description_parts.append(f"Found {len(mx_records)} mail server(s)")
            if exposed_info:
                description_parts.append(f"Exposed configuration data in TXT records")
            
            finding = Finding(
                id=f"finding_{uuid.uuid4().hex[:16]}",
                workspace_id=job.workspace_id,
                job_id=job.id,
                category="Information Disclosure",
                severity=Severity.LOW,
                title=f"DNS Information Disclosed for {domain}",
                description=". ".join(description_parts),
                attributes={
                    "domain": domain,
                    "ip_addresses": a_records,
                    "mx_records": mx_records,
                    "exposed_info": exposed_info,
                    "attack_vectors": [
                        "DNS Zone Transfer Attack",
                        "Subdomain Enumeration",
                        "Infrastructure Mapping",
                        "Phishing Target Identification"
                    ],
                    "recommendation": "Ensure DNS records are properly configured. Consider using DNSSEC to prevent DNS spoofing."
                }
            )
            db.add(finding)
            findings_created += 1
    
    db.commit()
    
    # Save results
    StorageService.save_json_artifact(artifact_dir, "dns_results.json", {
        "domains": results
    })
    
    return {
        "stdout": json.dumps(results, indent=2),
        "stderr": "",
        "execution_info": {
            "domains_queried": len(targets),
            "record_types": record_types,
            "command": f"dns_query record_types={','.join(record_types)}"
        },
        "tool_info": {
            "tool_name": "dnspython",
            "method": "direct_query"
        },
        "entities_created": entities_created,
        "relationships_created": relationships_created,
        "findings_created": findings_created
    }

"""Web crawler - real implementation using requests and BeautifulSoup."""
import uuid
import re
import requests
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session

from app.db.models import Job, Entity, Finding, Severity


def run_web_crawl(db: Session, job: Job, artifact_dir: str) -> dict:
    """
    Run web crawler to discover URLs, forms, and potential vulnerabilities.
    
    Args:
        db: Database session
        job: Job instance
        artifact_dir: Directory for artifacts
        
    Returns:
        Result dictionary
    """
    config = job.config
    targets = config.get("targets", [])
    max_depth = config.get("max_depth", 2)
    max_pages = config.get("max_pages", 50)
    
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
        
        crawler = WebCrawler(target, max_depth=max_depth, max_pages=max_pages)
        results = crawler.crawl()
        all_results.append(results)
        
        # Parse results and create entities/findings
        parsed = parse_crawl_results(db, job.workspace_id, job.id, target, results)
        entities_created += parsed['entities']
        findings_created += parsed['findings']
    
    db.commit()
    
    return {
        "stdout": f"Crawled {sum(r['pages_crawled'] for r in all_results)} pages",
        "stderr": "",
        "execution_info": {
            "targets_count": len(targets),
            "pages_crawled": sum(r['pages_crawled'] for r in all_results),
            "command": f"web_crawl max_depth={max_depth} max_pages={max_pages}"
        },
        "tool_info": {
            "tool_name": "web_crawler",
            "method": "requests + BeautifulSoup"
        },
        "entities_created": entities_created,
        "relationships_created": 0,
        "findings_created": findings_created
    }


class WebCrawler:
    """Simple web crawler to discover URLs and analyze pages."""
    
    def __init__(self, base_url: str, max_depth: int = 2, max_pages: int = 50):
        self.base_url = base_url
        self.base_domain = urlparse(base_url).netloc
        self.max_depth = max_depth
        self.max_pages = max_pages
        self.visited = set()
        self.to_visit = [(base_url, 0)]  # (url, depth)
        self.results = {
            "urls": [],
            "forms": [],
            "external_links": [],
            "emails": [],
            "comments": [],
            "pages_crawled": 0
        }
    
    def crawl(self) -> dict:
        """Crawl the website and collect information."""
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'ReconFusion/1.0 (Educational Purpose)'
        })
        
        while self.to_visit and len(self.visited) < self.max_pages:
            url, depth = self.to_visit.pop(0)
            
            if url in self.visited or depth > self.max_depth:
                continue
            
            try:
                response = session.get(url, timeout=10, allow_redirects=True)
                self.visited.add(url)
                self.results["pages_crawled"] += 1
                
                if response.status_code == 200 and 'text/html' in response.headers.get('Content-Type', ''):
                    self.analyze_page(url, response.text, depth)
                
            except Exception as e:
                pass  # Skip errors, continue crawling
        
        return self.results
    
    def analyze_page(self, url: str, html: str, depth: int):
        """Analyze a single page for interesting content."""
        soup = BeautifulSoup(html, 'html.parser')
        
        # Find all links
        for link in soup.find_all('a', href=True):
            href = link['href']
            full_url = urljoin(url, href)
            parsed = urlparse(full_url)
            
            # Internal link - add to crawl queue
            if parsed.netloc == self.base_domain or parsed.netloc == '':
                if full_url not in self.visited:
                    self.to_visit.append((full_url, depth + 1))
                    self.results["urls"].append(full_url)
            # External link
            elif parsed.netloc:
                self.results["external_links"].append(full_url)
        
        # Find forms
        for form in soup.find_all('form'):
            action = form.get('action', '')
            method = form.get('method', 'get').upper()
            inputs = [inp.get('name', '') for inp in form.find_all('input')]
            
            self.results["forms"].append({
                "url": url,
                "action": urljoin(url, action),
                "method": method,
                "inputs": inputs
            })
        
        # Find email addresses
        emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', html)
        self.results["emails"].extend(emails)
        
        # Find HTML comments
        comments = soup.find_all(string=lambda text: isinstance(text, str) and text.strip().startswith('<!--'))
        for comment in comments:
            self.results["comments"].append({
                "url": url,
                "comment": str(comment).strip()[:200]
            })


def parse_crawl_results(db: Session, workspace_id: str, job_id: str, target: str, results: dict) -> dict:
    """
    Parse crawl results and create entities/findings.
    
    Returns:
        Dict with counts of entities and findings created
    """
    entities_created = 0
    findings_created = 0
    
    try:
        # Create entities for discovered URLs
        for url in set(results["urls"][:50]):  # Limit to 50 unique URLs
            entity = Entity(
                id=f"entity_{uuid.uuid4().hex[:16]}",
                workspace_id=workspace_id,
                value=url,
                type="web_endpoint",
                attributes={"discovered_by": "web_crawl"}
            )
            db.add(entity)
            entities_created += 1
        
        # Create findings for forms (potential attack surfaces)
        if results["forms"]:
            for form in results["forms"][:10]:  # Limit to 10 forms
                severity = Severity.LOW
                title = f"Form discovered: {form['method']} {form['action']}"
                
                # Check for login forms
                if any(keyword in str(form['inputs']).lower() for keyword in ['password', 'username', 'login']):
                    severity = Severity.MEDIUM
                    title = f"Login form discovered at {form['url']}"
                
                finding = Finding(
                    id=f"finding_{uuid.uuid4().hex[:16]}",
                    workspace_id=workspace_id,
                    job_id=job_id,
                    category="Web",
                    title=title,
                    description=f"Web form found with method {form['method']} and inputs: {', '.join(form['inputs'])}",
                    severity=severity,
                    attributes={**form, "source": "web_crawl"}
                )
                db.add(finding)
                findings_created += 1
        
        # Create findings for emails (information disclosure)
        if results["emails"]:
            unique_emails = list(set(results["emails"]))[:20]
            finding = Finding(
                id=f"finding_{uuid.uuid4().hex[:16]}",
                workspace_id=workspace_id,
                job_id=job_id,
                category="OSINT",
                title=f"Email addresses discovered: {len(unique_emails)} found",
                description=f"Web crawler found {len(unique_emails)} email addresses that could be used for social engineering",
                severity=Severity.INFO,
                attributes={
                    "emails": unique_emails,
                    "attack_vectors": ["Social engineering", "Phishing", "OSINT"],
                    "source": "web_crawl"
                }
            )
            db.add(finding)
            findings_created += 1
        
        # Create findings for HTML comments (potential information disclosure)
        if results["comments"]:
            for comment_data in results["comments"][:5]:  # Limit to 5
                if len(comment_data['comment']) > 20:  # Skip trivial comments
                    finding = Finding(
                        id=f"finding_{uuid.uuid4().hex[:16]}",
                        workspace_id=workspace_id,
                        job_id=job_id,
                        category="Web",
                        title="HTML comment with potential information disclosure",
                        description=f"Found HTML comment at {comment_data['url']}: {comment_data['comment']}",
                        severity=Severity.LOW,
                        attributes={**comment_data, "source": "web_crawl"}
                    )
                    db.add(finding)
                    findings_created += 1
        
        # Summary finding
        finding = Finding(
            id=f"finding_{uuid.uuid4().hex[:16]}",
            workspace_id=workspace_id,
            job_id=job_id,
            category="Web",
            title=f"Web Crawl Summary: {results['pages_crawled']} pages analyzed",
            description=f"Discovered {len(results['urls'])} URLs, {len(results['forms'])} forms, {len(set(results['emails']))} emails",
            severity=Severity.INFO,
            attributes={
                "pages_crawled": results['pages_crawled'],
                "urls_found": len(results['urls']),
                "forms_found": len(results['forms']),
                "emails_found": len(set(results['emails'])),
                "external_links": len(results['external_links']),
                "source": "web_crawl"
            }
        )
        db.add(finding)
        findings_created += 1
        
    except Exception as e:
        print(f"Error parsing web crawl results: {e}")
    
    return {"entities": entities_created, "findings": findings_created}

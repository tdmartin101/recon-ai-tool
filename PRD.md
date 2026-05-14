# PRD — ReconFusion (Windows Local Web Recon App)

### Document control
- **Product name:** ReconFusion (working name)  
- **Owner:** Single student developer (you)  
- **Platform:** **Windows** laptop (local web UI + local backend)  
- **Execution:** Native recon tools run in **Docker containers** (Docker Desktop + WSL2)  
- **User model:** Single-user  
- **Outputs:** **PDF + Markdown + JSON** report bundle  
- **Core requirement:** Supports **passive OSINT + active enumeration** to build a comprehensive target profile  
- **Proof-of-authorization:** Required checkbox + audit log before running any module

---

## 1. Background & vision

### 1.1 Problem
Recon tooling is powerful but fragmented (CLI tools, websites, screenshots). This leads to:
- inconsistent documentation and evidence capture
- difficulty correlating OSINT ↔ infrastructure ↔ services ↔ web endpoints
- difficulty generating clean, repeatable reports

### 1.2 Solution
A **local, containerized web app** that:
- runs passive + active recon modules
- normalizes and correlates findings into a unified target profile
- automatically stores evidence artifacts (raw outputs, snapshots, metadata)
- provides relationship graph + timeline of actions
- exports **PDF/Markdown/JSON** deliverables

---

## 2. Goals & success criteria

### 2.1 Goals (v1)
- Create a target workspace, run recon modules, view correlated results, export reports—end-to-end within one app.
- Every recon run produces:
  - structured findings
  - raw artifacts (files)
  - provenance (module, config, timestamps, tool versions)
- High usability: defaults work; “Run recommended recon” produces usable results quickly.
- High accuracy: prefer machine-readable outputs (XML/JSON) and store raw + parsed outputs.

### 2.2 Success metrics
- **Time-to-first-report:** ≤ 15 minutes on a lab target.
- **Correlation coverage:** ≥ 80% of findings appear as entities with relationships in the graph.
- **Evidence completeness:** 100% of jobs have config + logs + artifact references.
- **Export quality:** PDF matches Markdown sections; JSON is complete and machine-usable.

---

## 3. Users & personas

### 3.1 Primary user
- **Single cybersecurity student**: needs repeatable recon and clean reporting for coursework.

### 3.2 Secondary viewer
- **Instructor/TA**: reviews outputs, expects scope/authorization acknowledgment and a traceable methodology.

---

## 4. Scope

### 4.1 In scope (v1)

#### Passive Reconnaissance (OSINT)
- **Data scraping:** curated connectors (news/press releases/job boards/CT logs/etc.) to infer personnel, operations, tech stack
- **Archive analysis:** Wayback Machine snapshots + change/diff analysis
- **IoT/device search:** Shodan API for internet-connected devices and banners (third-party indexed)
- **Code repository analysis:** GitHub API + optional secret scanning tool in container
- **Credential harvesting:** theHarvester-style email/subdomain gathering from public sources and/or connectors

#### Active Reconnaissance & Enumeration
- **Network mapping:** hosts + IPs + basic topology visualization
- **DNS interrogation:** DNS records + reverse lookups + subdomains
- **Port/service scanning:** open ports, services, OS fingerprinting (Nmap)
- **Banner grabbing:** capture and store banners/versions
- **Website crawling:** site map, robots.txt/sitemap.xml, tech detection
- **Web server checks:** Nikto informational findings
- **Directory brute-forcing:** Gobuster/DirBuster-style discovery
- **Traffic analysis:** PCAP import + analysis (tshark container)
- **Wireless scanning:** supports both:
  - **local agent mode** (live capture/collection)
  - **file-based import** (Kismet logs/PCAP)

#### Visualization & output
- Maltego-like **entity relationship graph**
- **Timeline** of recon jobs and changes
- Exports: **PDF + Markdown + JSON**

### 4.2 Out of scope (v1)
- Exploitation and payload delivery
- Credential stuffing / password spraying
- Privilege escalation / post-exploitation automation
- Continuous monitoring (unless later added)

---

## 5. Requirements (confirmed constraints)
1. Runs **locally** on your Windows laptop  
2. Must include **proof-of-authorization** step (checkbox) before any recon runs  
3. **Single user** (no multi-user auth needed)  
4. Executes native tools via **Docker containers**  
5. Wireless/traffic recon supports **local agent + file import**  
6. GitHub API key available  
7. No outbound restrictions  
8. Priorities: breadth + **accuracy + ease of use** + clean outputs  
9. Export formats: **PDF + Markdown + JSON**  
10. Active recon is **enabled by default** (not disabled), but still gated by authorization checkbox  
11. No target blocking (no denylist), but require explicit scope fields and logging

---

## 6. Product principles
- **Transparent:** show what ran, with what flags, on what targets.
- **Evidence-first:** raw outputs are stored and linkable from findings.
- **Scope-aware:** user must declare scope and acknowledge authorization.
- **Modular:** every recon feature is a module with defined inputs/outputs/artifacts.
- **Accurate by design:** parse XML/JSON first; store raw + parsed results.

---

## 7. Key user journeys

### 7.1 “Fast recon”
1. Create workspace (domain/IP/org)
2. Check authorization box (required)
3. Click **Run Recommended Recon**
4. Review findings + graph + timeline
5. Export PDF/Markdown/JSON

### 7.2 “Deep recon”
1. Add more scope inputs (CIDRs, ASNs, URLs)
2. Run targeted modules (Amass → Nmap → Nikto → Gobuster → crawl)
3. Import PCAP/Kismet logs (optional)
4. Add annotations
5. Export

---

## 8. Functional requirements

### 8.1 Workspace & authorization

#### FR-1: Create Target Workspace
- Inputs:
  - Target name (required)
  - Domains (0..n)
  - IPs/CIDRs (0..n)
  - Org name (optional)
  - Notes (optional)
- Output: Workspace created with unique ID and empty timeline

#### FR-2: Proof-of-authorization gate (required)
- UI checkbox: “I confirm I am authorized to test this target.”
- Backend enforcement: no job may start unless authorization is recorded
- Audit log must record:
  - timestamp
  - workspace_id
  - authorized=true
  - optional `authorization_note` free-text (e.g., lab name)

#### FR-3: Scope fields (required before jobs)
- Workspace must contain at least one scoped input:
  - domain OR IP/CIDR OR base URL
- Store scope in workspace metadata for reporting.

### 8.2 Job system

#### FR-4: Job queue + execution
- Jobs are created for each module run
- States: `queued`, `running`, `success`, `failed`, `canceled`
- Store for each job:
  - module name + version
  - tool/container image tag + digest (if available)
  - command executed (or command summary)
  - parameters used
  - timestamps
  - stdout/stderr logs
  - artifacts produced (paths + hashes)
  - parsed result counts (entities created, findings created)

#### FR-5: Artifact storage
- All raw outputs written to filesystem under:
  - `artifacts/<workspace_id>/jobs/<job_id>/...`
- Compute SHA-256 for key artifacts and store in `artifacts_manifest.json`.

---

## 9. Recon capabilities & module requirements

### 9.1 Passive Recon (OSINT)

#### FR-OSINT-1: Data scraping (Recon-ng style modules)
- Modular connector system with configurable sources.
- v1 ships 2–3 connectors (examples: job boards, news search, certificate transparency).
- Output:
  - People entities (if extracted)
  - Tech keywords/tags
  - Source URL + snippet/evidence
- Store provenance:
  - source, timestamp, module, query terms

#### FR-OSINT-2: Archive analysis (Wayback Machine)
- List available snapshots for a domain/path
- Fetch and store selected snapshots
- Compare two snapshots (diff)
- Output:
  - snapshot timeline
  - detected changes (content + tech indicators)
- Artifacts:
  - HTML pages + diff output + metadata

#### FR-OSINT-3: IoT/device search (Shodan)
- Query by domain/org/ASN/netblock where available
- Output:
  - Device entities with IP/port/banner summary/last seen/org/geo (if returned)
- Artifacts:
  - raw JSON response
- Must label results clearly as “third-party indexed” (not active scanning).

#### FR-OSINT-4: Code repository analysis (GitHub API + secret scanning)
- Use GitHub API key to:
  - enumerate repos
  - fetch metadata and optionally code content (within rate limits)
- Scan for:
  - exposed keys/tokens
  - risky configs (debug flags, hardcoded creds)
- Redaction:
  - display only partial secret values in UI and reports by default
- Artifacts:
  - repo list JSON
  - secret scan output (normalized + raw)

#### FR-OSINT-5: Credential harvesting (theHarvester-like)
- Gather emails and subdomains from public sources (depending on connectors/tools used)
- Output:
  - Email entities
  - Subdomain entities
  - Source provenance

### 9.2 Active Recon & Enumeration
> Active recon is enabled by default, but still requires authorization checkbox + scope fields.

#### FR-ACT-1: DNS interrogation
- Perform record lookups: A/AAAA/CNAME/MX/TXT/NS/SOA
- Reverse DNS where IPs are known
- Output:
  - Subdomain entities
  - DNSRecord entities
  - relationships: domain → subdomain; subdomain → IP; domain → MX

#### FR-ACT-2: External asset discovery (Amass)
- Enumerate subdomains and related assets
- Output:
  - expanded subdomain list + resolved IPs (where possible)
- Artifacts:
  - amass output files (raw + optional JSON)

#### FR-ACT-3: Network mapping + port/service scanning (Nmap)
- Scan profiles:
  - Quick (top ports)
  - Standard (top 1000 + version detection)
  - Full (1–65535)
- Output:
  - Host/IP entities
  - Port entities
  - Service entities + detected versions
  - OS guess (when enabled)
- Artifacts:
  - Nmap XML (primary), normal text, grepable output
- Parse Nmap XML into normalized findings.

#### FR-ACT-4: Banner grabbing
- Capture service banners for discovered open ports where applicable
- Store raw banner text and parsed version fields (with confidence)

#### FR-ACT-5: Website crawling + tech fingerprinting
- Crawl base URL(s) with depth and scope controls
- Parse:
  - robots.txt, sitemap.xml
  - tech indicators from headers and HTML/JS patterns
- Output:
  - WebEndpoint entities (URL, status, content-type)
  - Tech tags (framework/plugin hints)

#### FR-ACT-6: Directory brute forcing (Gobuster)
- Inputs: base URL, wordlist, extensions, threads
- Output:
  - discovered paths + status/length
- Artifacts:
  - raw gobuster output + normalized JSON

#### FR-ACT-7: Web server checks (Nikto)
- Informational checks for risky/outdated server signatures and common dangerous files
- Artifacts:
  - nikto output + normalized findings

#### FR-ACT-8: Packet capture + analysis (agent + import)
- Modes:
  - **Local agent:** starts/stops capture, uploads PCAP
  - **File import:** upload PCAP directly
- Analysis:
  - parse with `tshark` in container
- Outputs:
  - protocol summary
  - DNS queries and HTTP host extraction (when present)
  - top talkers, inferred subnets (best effort)

#### FR-ACT-9: Wireless scanning (Kismet + import)
- Modes:
  - **Local agent mode:** send AP metadata to app
  - **File-based import:** parse Kismet logs/PCAP
- Output fields:
  - SSID (hidden indicator), BSSID, channel, signal strength, security protocol
- Artifacts:
  - uploaded logs/PCAP + normalized AP list

---

## 10. Data model (normalized schema)

### 10.1 Entities
- `Workspace`
- `Job`, `Artifact`
- `Finding` (generic: category, severity, description, evidence refs)
- `Domain`, `Subdomain`, `DNSRecord`
- `IP`, `Netblock`, `ASN`
- `Host`, `Port`, `Service`, `OSGuess`, `Banner`
- `WebEndpoint`, `WebTech`
- `Person`, `Email`
- `Repo`, `SecretFinding`
- `Device` (IoT)
- `WirelessAP`
- `PacketCapture`, `TrafficFinding`

### 10.2 Relationships (examples)
- Domain → Subdomain
- Subdomain → IP
- IP → Host
- Host → Port → Service
- Service → Banner
- URL → WebEndpoint → WebTech
- Repo → SecretFinding
- Person ↔ Email
- Device ↔ IP/Port
- WirelessAP ↔ CaptureSession

---

## 11. UX requirements

### 11.1 Core screens
1. **Workspaces**
2. **Workspace Overview**
   - scope inputs + authorization status + run buttons
3. **Modules**
   - Passive/Active tabs + module configs
4. **Jobs**
   - queue + job detail + logs + artifacts
5. **Findings**
   - searchable, filterable table
6. **Graph**
   - node-link visualization (Maltego-like)
7. **Reports**
   - preview + export PDF/MD/JSON

### 11.2 Usability features
- “Run recommended recon” preset (configurable)
- For each finding: show provenance (job/module/source/timestamp)
- Allow user notes on findings (annotations)
- Tooltips for module settings and scan profiles

---

## 12. Reporting requirements

### 12.1 Export formats (required)
- **Markdown** `.md`
- **PDF**
- **JSON** bundle (entities, relationships, findings, jobs, artifact refs)

### 12.2 Report sections
- Title + target info + date
- Scope and authorization acknowledgment (checkbox record + note)
- Methodology (modules run + timestamps + key parameters)
- Findings summary (by category)
- Detailed findings (with evidence artifact references)
- Appendix: artifacts manifest + hashes

---

## 13. Security & safety requirements (local)
- Authorization checkbox required before jobs run (backend enforced)
- Store full audit timeline of actions
- Redact secret values by default in UI/exports
- Rate limits/concurrency settings per module (defaults reasonable, adjustable)
- Store tool outputs as artifacts and compute hashes

---

## 14. Non-functional requirements
- Runs fully local using Docker Desktop (WSL2)
- Works offline except external APIs (GitHub/Shodan/etc.)
- Isolated tool execution per module via containers
- Storage:
  - local DB (SQLite or Postgres container)
  - filesystem artifacts directory

---

## 15. MVP plan (v1)

### 15.1 Must-have
- Workspace + scope + authorization gate
- Job runner + artifacts + logs + hashing
- Modules:
  - Wayback archive
  - GitHub repo scan (API key)
  - DNS interrogation
  - Amass enumeration
  - Nmap scan + XML parsing
  - Web crawl + robots/sitemap + tech detection
  - Nikto
  - Gobuster
  - PCAP import + tshark analysis
  - Wireless import (Kismet logs/PCAP)
- Findings UI + Graph view
- Export PDF/Markdown/JSON

### 15.2 Nice-to-have
- Shodan integration
- Additional OSINT connectors (SpiderFoot-style)
- Diff two recon runs (change detection)
- ZAP/Burp import

---

## 16. Acceptance criteria (testable)
- Jobs cannot run unless authorization is recorded (UI + backend enforcement).
- Nmap module produces artifacts (XML/text) and parsed entities (hosts/ports/services).
- Gobuster/Nikto modules produce artifacts and normalized findings.
- GitHub module detects a seeded test secret and redacts value in UI/exports.
- PCAP import yields protocol summary and extracted DNS/HTTP metadata when present.
- Wireless import displays SSID/BSSID/channel/security/signal.
- Export generates Markdown + PDF + JSON bundle with full data + artifact refs + hashes.

---

# Implementation Notes (Windows + Docker)

## A) Recommended stack (Cursor-friendly)
- **Frontend:** React (Vite) + TypeScript
- **Backend API:** Python **FastAPI**
- **Queue/Workers:** **RQ** + Redis container
- **DB:** Postgres container (or SQLite for MVP)
- **Artifacts:** local filesystem folder
- **Graph UI:** Cytoscape.js
- **PDF export:** Playwright (HTML → PDF) recommended

## B) Local deployment on Windows
- Use **Docker Desktop** with **WSL2 backend**
- Use `docker compose` to run:
  - `frontend`
  - `api`
  - `worker`
  - `redis`
  - `db`
- Tool containers invoked by API/worker on demand:
  - `nmap`, `amass`, `nikto`, `gobuster`, `tshark`
  - optional: `gitleaks` or `trufflehog`

### Volume mounts
- Workspace artifacts: `./artifacts/<workspace_id>/...` mounted to `/work`
- Wordlists: `./wordlists` mounted read-only to `/wordlists`

## C) Tool execution contract
Backend provides:

- `run_tool(module_name, config, workspace_id) -> job_id`

Worker pipeline:
1. create job record (`queued`)
2. run tool container with mounted volumes
3. capture stdout/stderr into `logs.txt` + DB
4. write outputs to `/work/jobs/<job_id>/...`
5. compute SHA-256 hashes for key artifacts
6. parse outputs into normalized DB entities/relationships/findings
7. mark job `success`/`failed`

## D) Preferred tool outputs (for accuracy)
- **Nmap:** parse **XML** (`nmap.xml`) as primary
- **Amass:** prefer JSON if available; otherwise parse text
- **Gobuster/Nikto:** parse to normalized JSON after storing raw output
- **PCAP:** analyze via `tshark` and store derived JSON summaries
- **GitHub:** store API JSON + scanner output, redact secrets by default

---

# Module Interface Spec (Standard Contract)

This spec is the contract Cursor can implement consistently across modules.

## 1) Module definition (static metadata)
Each module defines a `module.json` like:

```json
{
  "id": "nmap_scan",
  "name": "Nmap Scan",
  "type": "active",
  "version": "1.0.0",
  "description": "Port scanning, service detection, optional OS fingerprinting",
  "inputs_schema_ref": "schemas/nmap_scan.input.json",
  "outputs_schema_ref": "schemas/common.output.json",
  "artifacts": ["nmap.xml", "nmap.txt", "nmap.gnmap"]
}
```

## 2) Standard job request payload (API → worker)
`POST /api/workspaces/{workspace_id}/jobs`

```json
{
  "module_id": "nmap_scan",
  "workspace_id": "ws_123",
  "run_label": "standard_scan",
  "config": {
    "targets": ["example.com", "10.0.0.0/24"],
    "profile": "standard",
    "enable_os_fingerprint": true
  }
}
```

## 3) Standard job result payload (worker → API/DB)
### 3.1 Job record (high-level)
```json
{
  "job_id": "job_456",
  "workspace_id": "ws_123",
  "module_id": "nmap_scan",
  "status": "success",
  "started_at": "2026-02-08T12:34:56Z",
  "ended_at": "2026-02-08T12:40:10Z",
  "tool": {
    "container_image": "reconfusion/nmap:latest",
    "tool_name": "nmap",
    "tool_version": "7.95"
  },
  "execution": {
    "command": "nmap -sV -O -T3 -oX /work/jobs/job_456/nmap.xml ...",
    "exit_code": 0
  },
  "artifacts": [
    {"path": "artifacts/ws_123/jobs/job_456/nmap.xml", "sha256": "<hash>"},
    {"path": "artifacts/ws_123/jobs/job_456/nmap.txt", "sha256": "<hash>"}
  ],
  "stats": {
    "entities_created": 142,
    "relationships_created": 310,
    "findings_created": 27
  }
}
```

### 3.2 Standard normalized outputs (common.output.json)
All modules should emit these top-level arrays (even if empty):

```json
{
  "entities": [],
  "relationships": [],
  "findings": [],
  "evidence_refs": []
}
```

## 4) Entity schema (normalized)
```json
{
  "entity_id": "ent_001",
  "type": "IP",
  "value": "10.0.0.5",
  "attributes": {
    "source": "nmap_scan",
    "confidence": 0.9
  }
}
```

## 5) Relationship schema (normalized)
```json
{
  "relationship_id": "rel_001",
  "type": "RESOLVES_TO",
  "from_entity_id": "ent_subdomain_01",
  "to_entity_id": "ent_ip_99",
  "attributes": {
    "source": "dns_interrogation",
    "confidence": 0.85
  }
}
```

## 6) Finding schema (normalized)
```json
{
  "finding_id": "f_001",
  "category": "Web",
  "severity": "info",
  "title": "robots.txt discovered",
  "description": "robots.txt present and lists disallowed paths",
  "evidence_refs": ["ev_robots_01"],
  "attributes": {
    "module_id": "web_crawl",
    "confidence": 0.9
  }
}
```

## 7) Evidence reference schema
```json
{
  "evidence_id": "ev_robots_01",
  "type": "artifact",
  "path": "artifacts/ws_123/jobs/job_789/robots.txt",
  "sha256": "<hash>",
  "note": "Fetched during crawl"
}
```

---

# Suggested Folder Structure (Cursor Project Layout)

```text
reconfusion/
  README.md
  PRD.md
  docker-compose.yml

  frontend/
    package.json
    vite.config.ts
    src/
      app/
      components/
      pages/
      api/
      graph/

  backend/
    pyproject.toml
    app/
      main.py
      config.py

      api/
        routes/
          workspaces.py
          jobs.py
          findings.py
          reports.py
          uploads.py

      core/
        authz.py            # authorization checkbox enforcement
        scope.py            # workspace scope validation helpers
        storage.py          # artifact paths, hashing, manifest
        exports/
          markdown.py
          pdf.py
          bundle_json.py

      db/
        models.py
        schemas.py
        migrations/

      jobs/
        queue.py            # RQ enqueue helpers
        worker.py           # worker entrypoint
        runners/            # tool container runners
          docker_runner.py
        parsers/            # output parsers → normalized entities/findings
          nmap_parser.py
          amass_parser.py
          gobuster_parser.py
          nikto_parser.py
          tshark_parser.py
          github_parser.py
          wayback_parser.py
        modules/            # module metadata + schemas
          nmap_scan/
            module.json
            schemas/
              input.json
          amass_enum/
          web_crawl/
          gobuster/
          nikto/
          pcap_analyze/
          wireless_import/
          github_scan/
          wayback/

  agent/                   # optional local agent (stretch goal)
    README.md
    src/
      agent_main.py        # start/stop capture, upload artifacts
      capture/
      wireless/

  wordlists/
    common.txt
    dirs-small.txt
    subdomains.txt

  artifacts/               # generated at runtime (gitignored)
    ws_<id>/jobs/job_<id>/...

  scripts/
    dev.ps1
    seed_demo_data.ps1
```

### Notes
- Keep `artifacts/` out of git (`.gitignore`).
- Prefer machine-readable outputs stored alongside raw logs.
- Parsers convert tool outputs into the normalized schema in `common.output.json`.


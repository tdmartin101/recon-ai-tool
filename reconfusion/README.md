# ReconFusion - Web-Based Reconnaissance Platform

A comprehensive, Docker-based web reconnaissance platform for security testing and penetration testing coursework.

## 🎯 Features

- **Authorization-Gated Reconnaissance**: Mandatory authorization checkbox before any scanning
- **13 Reconnaissance Modules**: Both passive OSINT and active enumeration tools
- **Entity Relationship Graph**: Maltego-style visualization of discovered assets
- **Professional Reporting**: Export findings as PDF, Markdown, and JSON
- **Containerized Execution**: All tools run in isolated Docker containers
- **Audit Logging**: Complete traceability of all reconnaissance actions

## 📋 Prerequisites

Before starting, ensure you have:

1. **Docker Desktop** with WSL2 (Windows)
   - Follow the setup guide in [BEGINNER_SETUP_GUIDE.md](../BEGINNER_SETUP_GUIDE.md)
2. **No API keys required** for built-in DNS, Nmap, Web Crawl, Nikto, and Directory scans

## 🚀 Quick Start

### 1. Configure Environment

Copy the example environment file:

```powershell
cd reconfusion
Copy-Item .env.example .env
```

Edit `.env` and ensure required app settings are present (`DATABASE_URL`, `REDIS_URL`, `SECRET_KEY`).

### 2. Start the Application

```powershell
docker compose up -d
```

This will start:
- **Frontend** (React): http://localhost:5173
- **API** (FastAPI): http://localhost:8000
- **Worker** (RQ): Background job processor
- **Database** (PostgreSQL): Data storage
- **Redis**: Job queue

### 3. Access the Application

Open your browser to: **http://localhost:5173**

## 📖 Usage Guide

### Creating a Workspace

1. Click **"New Workspace"**
2. Fill in:
   - Workspace name
   - Target domains (one per line)
   - Target IPs/CIDRs (one per line)
   - Organization name (optional)
   - Notes (optional)
3. Click **"Create Workspace"**

### Authorizing Reconnaissance

**⚠️ IMPORTANT**: You must authorize before running any reconnaissance.

1. Open your workspace
2. Read the authorization requirements
3. Enter an authorization note (e.g., "IST 4620 Lab Environment")
4. Check the authorization checkbox
5. Click **"Authorize Workspace"**

### Running Reconnaissance

#### Quick Start (Recommended)
Click **"Run Recommended Recon"** to automatically run:
- DNS interrogation
- Amass subdomain enumeration
- Nmap port scanning

#### Manual Module Selection
1. Navigate to the workspace detail page
2. Choose specific modules to run
3. Configure module parameters
4. Click "Run"

### Viewing Results

- **Jobs**: Monitor reconnaissance job status and logs
- **Findings**: Browse all discoveries with filtering
- **Entities**: View discovered assets (IPs, domains, services)
- **Graph**: Visualize relationships between entities

### Generating Reports

1. Navigate to workspace detail page
2. Click **"Generate Reports"**
3. Download:
   - **Markdown**: Human-readable report
   - **PDF**: Professional formatted report
   - **JSON**: Machine-readable complete data

## 🔧 Available Modules

### Passive Reconnaissance (OSINT)
- **Wayback Machine**: Historical snapshots and changes
- **GitHub Scanning**: Repository discovery and secret detection
- **theHarvester**: Email and subdomain gathering
- **Shodan**: IoT device and service discovery

### Active Reconnaissance
- **DNS Interrogation**: Comprehensive DNS records lookup
- **Amass**: Subdomain enumeration
- **Nmap**: Port scanning and service detection
- **Web Crawling**: Site mapping and tech detection
- **Gobuster**: Directory brute forcing
- **Nikto**: Web server vulnerability checks
- **PCAP Analysis**: Traffic analysis and protocol extraction
- **Wireless Import**: Wireless scan file analysis

## 🏗️ Architecture

```
┌─────────────┐      ┌──────────┐      ┌─────────────┐
│   Browser   │─────▶│  React   │─────▶│   FastAPI   │
│             │      │ Frontend │      │     API     │
└─────────────┘      └──────────┘      └─────────────┘
                                              │
                          ┌───────────────────┼────────────────┐
                          │                   │                │
                     ┌────▼────┐         ┌───▼────┐     ┌────▼────┐
                     │  Redis  │         │  Posta │     │   RQ    │
                     │  Queue  │         │  greSQL│     │ Worker  │
                     └─────────┘         └────────┘     └────┬────┘
                                                              │
                                                         ┌────▼────┐
                                                         │  Docker │
                                                         │  Tools  │
                                                         └─────────┘
```

## 📁 Project Structure

```
reconfusion/
├── backend/              # FastAPI application
│   ├── app/
│   │   ├── api/         # API routes
│   │   ├── core/        # Core services (auth, storage, exports)
│   │   ├── db/          # Database models and schemas
│   │   └── jobs/        # Job execution and modules
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/            # React application
│   ├── src/
│   │   ├── pages/       # Page components
│   │   ├── lib/         # API client
│   │   └── App.tsx
│   ├── package.json
│   └── Dockerfile.dev
├── wordlists/           # Wordlists for tools
├── artifacts/           # Generated at runtime (gitignored)
└── docker-compose.yml   # Docker services configuration
```

## 🛠️ Development

### Viewing Logs

```powershell
# All services
docker compose logs -f

# Specific service
docker compose logs -f api
docker compose logs -f worker
```

### Rebuilding After Code Changes

```powershell
# Rebuild and restart
docker compose down
docker compose up -d --build
```

### Accessing the Database

```powershell
docker compose exec db psql -U reconfusion -d reconfusion
```

### Stopping the Application

```powershell
docker compose down
```

## 🔒 Security Considerations

1. **Authorization**: Always required before running reconnaissance
2. **Scope**: Clearly define target scope in workspace
3. **Audit Logs**: All actions are logged with timestamps
4. **Secret Redaction**: API keys and secrets are automatically redacted in outputs
5. **Docker Isolation**: Each tool runs in an isolated container
6. **Local Only**: Application runs entirely on your local machine

## 📝 Adding New Modules

See `backend/app/jobs/modules/MODULE_TEMPLATE.py` for the module structure.

Steps:
1. Create module directory: `backend/app/jobs/modules/your_module/`
2. Add `module.json` with metadata
3. Create `your_module_runner.py` with `run_your_module()` function
4. Import in `backend/app/jobs/worker.py`
5. Test with a workspace

## 🐛 Troubleshooting

### Docker Won't Start
```powershell
wsl --update
wsl --set-default-version 2
# Restart Docker Desktop
```

### Container Errors
```powershell
# View detailed logs
docker compose logs -f api

# Restart services
docker compose restart
```

### Database Connection Issues
```powershell
# Reset database
docker compose down -v
docker compose up -d
```

### Port Already in Use
```powershell
# Find process using port (e.g., 8000)
netstat -ano | findstr :8000

# Kill process by PID
taskkill /PID <PID> /F
```

## 📚 Additional Documentation

- [Beginner Setup Guide](../BEGINNER_SETUP_GUIDE.md) - Step-by-step Docker and API key setup
- [Setup Instructions](../SETUP_INSTRUCTIONS.md) - Quick reference
- [PRD](../PRD.md) - Complete product requirements

## 🎓 For Students

This tool is designed for cybersecurity coursework. Remember:

1. **Always obtain authorization** before scanning any target
2. **Use only in lab environments** or with explicit permission
3. **Document your authorization** in the workspace notes
4. **Include the generated reports** in your lab submissions
5. **Follow your course guidelines** on acceptable testing targets

## 📄 License

This is a student project for educational purposes in IST 4620 - Penetration Testing and Ethical Hacking.

## 🤝 Contributing

To extend functionality:
1. Add new reconnaissance modules following the template
2. Enhance entity parsers for better data extraction
3. Improve graph visualization with additional layouts
4. Add more export formats or report sections

## 📞 Support

If you encounter issues:
1. Check the troubleshooting section above
2. Review Docker Desktop logs
3. Verify API keys are correctly configured
4. Ensure all Docker containers are running: `docker compose ps`

---

**Remember**: With great power comes great responsibility. Always obtain proper authorization before conducting reconnaissance on any target.

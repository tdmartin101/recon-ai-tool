# ReconFusion Quick Start Checklist

Use this checklist to get ReconFusion running for the first time.

## ☐ Phase 1: Prerequisites (One-Time Setup)

### Docker Desktop
- ☐ Download Docker Desktop from docker.com
- ☐ Install with WSL2 enabled
- ☐ Verify installation: `docker --version`
- ☐ Test Docker: `docker run hello-world`
- ☐ Ensure Docker Desktop is running (whale icon in system tray)

### API Keys
- ☐ Log into GitHub
- ☐ Go to Settings → Developer settings → Personal access tokens
- ☐ Create token with `repo` and `read:org` scopes
- ☐ Copy and save token (starts with `ghp_`)
- ☐ (Optional) Create Shodan account and get API key

## ☐ Phase 2: Configuration (One-Time Setup)

### Environment Setup
- ☐ Open PowerShell
- ☐ Navigate to `reconfusion` directory
- ☐ Copy .env file: `Copy-Item .env.example .env`
- ☐ Edit .env in a text editor
- ☐ Paste your GitHub token after `GITHUB_TOKEN=`
- ☐ (Optional) Paste Shodan key after `SHODAN_API_KEY=`
- ☐ Save and close .env

### Verify Files
- ☐ Confirm `docker-compose.yml` exists
- ☐ Confirm `.env` exists and has your keys
- ☐ Confirm `backend/` and `frontend/` directories exist

## ☐ Phase 3: First Startup

### Start Services
- ☐ Open PowerShell in `reconfusion` directory
- ☐ Run: `.\start.ps1` (or `docker compose up -d`)
- ☐ Wait 60 seconds for services to initialize
- ☐ Check status: `docker compose ps` (all should be "running")

### Access Application
- ☐ Open browser
- ☐ Go to: http://localhost:5173
- ☐ Verify you see the ReconFusion interface
- ☐ Verify sidebar shows: Workspaces, Jobs, Findings, Graph, Reports

## ☐ Phase 4: First Reconnaissance

### Create Workspace
- ☐ Click "New Workspace" button
- ☐ Enter workspace name: `Test Lab 1`
- ☐ Add domain: `scanme.nmap.org`
- ☐ Add IP: `45.33.32.156`
- ☐ Add notes: `IST 4620 practice - authorized test target`
- ☐ Click "Create Workspace"
- ☐ Verify workspace appears in list

### Authorize Workspace
- ☐ Click on your new workspace
- ☐ Read the authorization warning
- ☐ Enter authorization note: `IST 4620 Lab - Public test server`
- ☐ Check the authorization checkbox
- ☐ Click "Authorize Workspace"
- ☐ Verify authorization section turns green

### Run Reconnaissance
- ☐ Click "Run Recommended Recon"
- ☐ Verify success message appears
- ☐ Scroll to "Recent Jobs" section
- ☐ Verify jobs appear with status "queued" or "running"
- ☐ Wait 2-5 minutes
- ☐ Refresh page to see updated statuses
- ☐ Verify jobs show "success" status

### View Results
- ☐ Click "Findings" in sidebar
- ☐ Verify you see discovered entities (IPs, ports, etc.)
- ☐ Click "Graph" in sidebar
- ☐ Verify graph visualization is visible
- ☐ Return to workspace detail page

### Generate Report
- ☐ Navigate to Reports section
- ☐ Click "Generate Reports"
- ☐ Wait for generation to complete
- ☐ Download Markdown report
- ☐ Download JSON bundle
- ☐ Open reports to verify content

## ☐ Phase 5: Verification

### System Health
- ☐ All Docker containers running: `docker compose ps`
- ☐ No error messages in logs: `docker compose logs`
- ☐ Web interface loads properly
- ☐ Jobs complete successfully
- ☐ Reports generate successfully

### Troubleshooting (If Needed)
- ☐ If page won't load: restart services `docker compose restart`
- ☐ If jobs stuck: check worker logs `docker compose logs worker`
- ☐ If database errors: reset `docker compose down -v && docker compose up -d`
- ☐ If Docker issues: restart Docker Desktop

## ☐ Phase 6: Shutdown

### Proper Shutdown
- ☐ Open PowerShell in `reconfusion` directory
- ☐ Run: `.\stop.ps1` (or `docker compose down`)
- ☐ Verify containers stopped: `docker compose ps`
- ☐ Note: Your data is preserved for next startup

## ✅ Success Criteria

You're ready when:
- ✅ Docker Desktop running smoothly
- ✅ ReconFusion web interface accessible
- ✅ Workspace created and authorized
- ✅ At least one job completed successfully
- ✅ Findings visible in the interface
- ✅ Reports generated and downloaded

---

## 📞 Need Help?

If you're stuck on any step:

1. **Check the step above** - make sure you completed ALL previous steps
2. **Review documentation**:
   - `BEGINNER_SETUP_GUIDE.md` - Detailed Docker/API setup
   - `GETTING_STARTED.md` - Step-by-step usage guide
   - `README.md` - Complete reference
3. **Check logs**: `docker compose logs -f`
4. **Restart fresh**: `docker compose down && docker compose up -d`

---

## 🎯 For Your Class

Once you've completed this checklist, you're ready to:
- ✅ Use ReconFusion for lab assignments
- ✅ Generate professional reports
- ✅ Demonstrate proper authorization practices
- ✅ Conduct ethical reconnaissance

**Remember**: Always obtain authorization before scanning any target!

---

## 🔄 Daily Usage (After Initial Setup)

Next time you use ReconFusion:

1. ☐ Start Docker Desktop
2. ☐ Run: `.\start.ps1`
3. ☐ Open: http://localhost:5173
4. ☐ Continue your work!

Your previous workspaces and data will still be there!

---

**Print this checklist and check off items as you complete them!**

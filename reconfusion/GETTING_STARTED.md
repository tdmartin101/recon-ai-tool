# Getting Started with ReconFusion

This guide will walk you through your first reconnaissance scan from start to finish.

## Prerequisites Checklist

Before starting, verify you have completed:
- ✅ Docker Desktop installed and running
- ✅ GitHub Personal Access Token obtained
- ✅ `.env` file configured with your API keys

If not, see [BEGINNER_SETUP_GUIDE.md](../BEGINNER_SETUP_GUIDE.md).

## Step 1: Start ReconFusion

Open PowerShell in the `reconfusion` directory:

```powershell
cd "C:\Users\trevo\Documents\CSUSB\IST 4620 - Pentest\Web-Based Recon App\reconfusion"
docker compose up -d
```

Wait about 30-60 seconds for all services to start.

Verify everything is running:
```powershell
docker compose ps
```

You should see all services with status "running".

## Step 2: Open the Application

Open your web browser and navigate to:
```
http://localhost:5173
```

You should see the ReconFusion dashboard with a sidebar and "Workspaces" page.

## Step 3: Create Your First Workspace

1. Click the **"New Workspace"** button (top right)
2. Fill in the form:
   ```
   Workspace Name: My First Recon Lab
   
   Domains (one per line):
   scanme.nmap.org
   
   IPs/CIDRs (one per line):
   45.33.32.156
   
   Organization Name: Nmap Test Server
   
   Notes: IST 4620 practice lab - authorized test target
   ```
3. Click **"Create Workspace"**

You'll see your new workspace appear as a card.

## Step 4: Authorize the Workspace

**⚠️ CRITICAL STEP** - You cannot run reconnaissance without authorization.

1. Click on your workspace card to open it
2. You'll see a yellow "Authorization Status" section
3. Read the authorization warning
4. In the "Authorization Note" field, type:
   ```
   IST 4620 Lab - Using publicly authorized test server (scanme.nmap.org)
   ```
5. Check the checkbox: "I confirm I am authorized to test these targets"
6. Click **"Authorize Workspace"**

The authorization section will turn green, showing you're authorized!

## Step 5: Run Recommended Reconnaissance

Now you can run your first scan:

1. In the workspace detail page, find the **"Quick Actions"** section
2. Click **"Run Recommended Recon"**
3. A success message will appear showing jobs were queued

The recommended recon will run:
- DNS interrogation
- Amass subdomain enumeration  
- Nmap port scanning

## Step 6: Monitor Job Progress

1. Scroll down to **"Recent Jobs"** section
2. You'll see your jobs with statuses:
   - `queued` - Waiting to run
   - `running` - Currently executing
   - `success` - Completed successfully
   - `failed` - Had an error

Jobs typically take 1-5 minutes to complete depending on the target.

**Tip**: Refresh the page to see updated job statuses.

## Step 7: View Findings

Once jobs complete successfully:

1. Click **"Findings"** in the sidebar
2. Browse discovered information
3. Filter by category or severity

You'll see entities like:
- IP addresses
- Open ports
- Services
- DNS records

## Step 8: View the Graph

1. Click **"Graph"** in the sidebar
2. See a visual representation of discovered entities and their relationships
3. Click nodes to see details

This shows how different assets are connected (e.g., domain → IP → ports → services).

## Step 9: Generate Reports

Generate professional reports for your lab submission:

1. Return to your workspace detail page
2. Navigate to the **Reports** section (or use sidebar)
3. Click **"Generate Reports"**
4. Download your reports:
   - **Markdown (.md)**: Human-readable text format
   - **PDF (.pdf)**: Professional formatted document
   - **JSON (.json)**: Machine-readable data for further analysis

**For Class Submission**: Use the PDF or Markdown report!

## Step 10: Stopping the Application

When you're done:

```powershell
docker compose down
```

This stops all containers but **preserves your data**. Next time you run `docker compose up -d`, your workspaces and findings will still be there!

---

## Common Issues and Solutions

### Issue: Page won't load at localhost:5173

**Solution**:
```powershell
# Check if services are running
docker compose ps

# If not running, start them
docker compose up -d

# Wait 60 seconds and try again
```

### Issue: Jobs stay "queued" and never run

**Solution**:
```powershell
# Check worker logs
docker compose logs -f worker

# Restart worker
docker compose restart worker
```

### Issue: "Authorization required" error when running jobs

**Solution**: You forgot to authorize! Go back to workspace detail page and complete the authorization step.

### Issue: Nmap scan fails

**Possible causes**:
- Target is offline
- Firewall blocking
- Invalid IP/domain

**Solution**: Check job logs in the job detail view for specific error messages.

---

## Next Steps

Now that you've completed your first reconnaissance:

### Expand Your Skills
1. Try different targets (with permission!)
2. Run individual modules with custom configuration
3. Upload PCAP files for analysis
4. Add annotations to findings

### Module-Specific Testing

#### DNS Only
```
Domains: example.com
Modules: DNS Interrogation only
```

#### Port Scanning
```
IPs: 45.33.32.156
Modules: Nmap Scan (try different profiles: quick, standard, full)
```

#### Web Reconnaissance
```
Domains: scanme.nmap.org
Modules: Web Crawl → Gobuster → Nikto
```

### Best Practices

1. **Always document authorization** in the workspace notes
2. **Start with quick scans** before running comprehensive ones
3. **Review job logs** if something fails
4. **Export reports regularly** for your records
5. **Use descriptive workspace names** to organize multiple labs

### Safety Reminders

- ⚠️ **Never scan targets without permission**
- ✅ **Always use authorized lab environments**
- 📝 **Document your authorization clearly**
- 🎓 **Follow your course guidelines**
- 🔒 **Respect rate limits and target resources**

---

## Keyboard Shortcuts & Tips

- **Refresh job status**: Just refresh the page (F5)
- **Quick navigation**: Use sidebar links
- **Multiple workspaces**: Create one per target/lab
- **Job logs**: Click on any job to see detailed output
- **Entity details**: Click on any entity in the graph for more info

---

## Lab Submission Checklist

For your IST 4620 lab submissions, include:

- ✅ PDF or Markdown report from ReconFusion
- ✅ Screenshot showing authorized workspace
- ✅ Screenshots of key findings
- ✅ Explanation of methodology used
- ✅ Authorization note clearly visible in report

---

## Getting Help

If you're stuck:

1. **Check this guide** - most common issues are covered
2. **Review README.md** - comprehensive reference
3. **Check Docker logs**: `docker compose logs -f`
4. **Verify prerequisites** - Docker running, API keys configured
5. **Start fresh**: `docker compose down && docker compose up -d`

---

## Example Lab Workflow

Here's a typical workflow for a class assignment:

```
1. Read lab assignment requirements
2. Identify authorized targets
3. Create workspace in ReconFusion
4. Document authorization source in notes
5. Authorize workspace with clear note
6. Run recommended recon OR select specific modules
7. Monitor jobs until complete
8. Review findings and take notes
9. Generate reports (PDF + Markdown)
10. Take screenshots of key findings
11. Submit: report + screenshots + documentation
```

---

**Congratulations! You're now ready to use ReconFusion for your cybersecurity coursework!**

Remember: Professional penetration testers always obtain proper authorization. This practice starts in school!

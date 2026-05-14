# Complete Beginner's Setup Guide for ReconFusion

This guide assumes you've never used Docker or created API keys before. Follow each step carefully.

---

## Part 1: Installing Docker Desktop (15-20 minutes)

### What is Docker?
Docker is a tool that lets us run applications in isolated "containers." ReconFusion uses Docker to run security tools (like Nmap, Nikto, etc.) safely and consistently on your Windows machine.

### Step-by-Step Docker Installation

#### Step 1: Check Windows Version
1. Press `Windows Key + R`
2. Type `winver` and press Enter
3. You should see Windows 10 version 19041+ or Windows 11
4. If not, you may need to update Windows first

#### Step 2: Enable WSL2 (Windows Subsystem for Linux)

**What is WSL2?** It's a Linux environment that runs inside Windows. Docker needs it to work properly.

1. **Open PowerShell as Administrator**:
   - Click Start menu
   - Type "PowerShell"
   - Right-click "Windows PowerShell"
   - Choose "Run as administrator"
   - Click "Yes" if prompted

2. **Install WSL2**:
   Copy and paste this command into PowerShell and press Enter:
   ```powershell
   wsl --install
   ```
   
   This will take 5-10 minutes. You'll see text scrolling as it installs.

3. **Restart your computer** when prompted

4. **After restart**, PowerShell may open automatically asking you to create a Linux username and password:
   - Username: Use something simple like `recon` or your first name (lowercase, no spaces)
   - Password: Type a password (you won't see it as you type - this is normal)
   - Retype password
   - **REMEMBER THIS PASSWORD!** Write it down if needed.

5. **Verify WSL2 is working**:
   - Open PowerShell again (doesn't need to be as administrator this time)
   - Run:
     ```powershell
     wsl --list --verbose
     ```
   - You should see something like:
     ```
     NAME      STATE           VERSION
     * Ubuntu    Running         2
     ```
   - The VERSION column should show **2** (not 1)

#### Step 3: Download Docker Desktop

1. Open your web browser
2. Go to: **https://www.docker.com/products/docker-desktop/**
3. Click the big blue button: **"Download for Windows"**
4. The file will be about 500MB - this may take a few minutes to download
5. Look for the file: **Docker Desktop Installer.exe** in your Downloads folder

#### Step 4: Install Docker Desktop

1. **Double-click** the installer file you just downloaded
2. If Windows asks "Do you want to allow this app to make changes?", click **Yes**

3. **Installation Options Screen**:
   - ✅ **Make sure "Use WSL 2 instead of Hyper-V" is CHECKED**
   - ✅ "Add shortcut to desktop" (optional, but helpful)
   - Click **OK**

4. **Wait for installation** (5-10 minutes)
   - You'll see a progress bar
   - When finished, click **"Close and restart"**

5. **Your computer will restart** - this is normal!

#### Step 5: Start Docker Desktop (First Time)

1. After your computer restarts, Docker Desktop should open automatically
   - If not, click the Start menu and type "Docker Desktop", then click it

2. **Accept the Service Agreement** if prompted

3. **Choose your settings**:
   - If asked about WSL 2, choose **"Use WSL 2"** (should be default)
   - If asked to sign in, you can **skip** this - we don't need a Docker account

4. **Wait for Docker to start** (first time takes 2-3 minutes)
   - You'll see a whale icon in your system tray (bottom-right near the clock)
   - When it says "Docker Desktop is running", you're ready!

#### Step 6: Verify Docker is Working

1. **Open PowerShell** (doesn't need to be administrator)

2. **Test Docker**:
   ```powershell
   docker --version
   ```
   You should see something like:
   ```
   Docker version 24.0.7, build afdd53b
   ```

3. **Test Docker Compose** (also needed):
   ```powershell
   docker compose version
   ```
   You should see:
   ```
   Docker Compose version v2.23.3
   ```

4. **Run a test container** (this proves everything works):
   ```powershell
   docker run hello-world
   ```
   
   You'll see:
   - "Unable to find image... " - this is normal!
   - Docker will download a tiny test image
   - Then you'll see a message: **"Hello from Docker!"**
   - If you see this, Docker is working perfectly! ✅

---

## Part 2: Getting Your GitHub API Key (5 minutes)

### What is a GitHub API Key?
It's like a password that lets ReconFusion access GitHub's information on your behalf. We'll use it to scan code repositories for security issues.

### Step-by-Step GitHub Token Creation

#### Step 1: Log in to GitHub

1. Go to **https://github.com**
2. If you don't have an account:
   - Click **"Sign up"** (top-right)
   - Create a free account
   - Verify your email address
3. If you have an account, click **"Sign in"**

#### Step 2: Navigate to Settings

1. Once logged in, click your **profile picture** (top-right corner)
2. Click **"Settings"** in the dropdown menu
3. On the left sidebar, scroll all the way down
4. Click **"Developer settings"** (near the bottom)

#### Step 3: Create Personal Access Token

1. In the left sidebar, click **"Personal access tokens"**
2. Click **"Tokens (classic)"**
3. Click the button: **"Generate new token"** → **"Generate new token (classic)"**

4. **You may need to enter your GitHub password** - this is normal for security

5. **Fill out the form**:

   **Note** (description):
   ```
   ReconFusion Scanner for IST 4620
   ```

   **Expiration**:
   - Choose **"90 days"** (or "Custom" if you need it longer for your class)

   **Select scopes** (these are permissions):
   - Scroll down and check these boxes:
     - ✅ **repo** (this will auto-check several sub-boxes - that's correct)
     - ✅ **read:org** (scroll down to "admin:org" section, check only "read:org")
   
6. Scroll to the bottom and click the green button: **"Generate token"**

#### Step 4: Save Your Token (IMPORTANT!)

1. You'll see a green box with a long string like: `ghp_AbCdEf123456789...`

2. **THIS IS YOUR ONLY CHANCE TO SEE IT!**
   - Click the **copy icon** (two overlapping squares) next to the token
   - Or manually select it and copy (Ctrl+C)

3. **Save it immediately**:
   - Open Notepad (Windows key → type "Notepad")
   - Paste the token (Ctrl+V)
   - Save the file as: `github-token.txt` on your Desktop
   - **Keep this file safe** - treat it like a password!

4. Example of what it looks like:
   ```
   ghp_1234567890abcdefghijklmnopqrstuvwxyz12
   ```

✅ **GitHub token obtained!**

---

## Part 3: Getting Your Shodan API Key (OPTIONAL - 5 minutes)

### What is Shodan?
Shodan is a search engine for Internet-connected devices (IoT devices, servers, webcams, etc.). It's useful for recon but **optional** - you can skip this if you want.

### Do I Need This?
- **No** - it's optional for the class project
- **Yes** - if you want to search for IoT devices and get more comprehensive results

### If You Want Shodan (Optional Steps):

#### Step 1: Create Shodan Account

1. Go to **https://account.shodan.io/register**
2. Fill out the form:
   - Username: (choose anything)
   - Email: Your email address
   - Password: Create a password
3. Click **"Create Account"**
4. **Check your email** and click the verification link

#### Step 2: Get Your API Key

1. Log in at **https://account.shodan.io/login**
2. You'll be taken to your account page automatically
3. Look near the top - you'll see:
   ```
   API Key: XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
   ```
4. Click the key to copy it
5. **Save it in your Notepad file** with your GitHub token:
   ```
   GitHub Token: ghp_1234567890abcdefghijklmnopqrstuvwxyz12
   Shodan Key: ABCDEF1234567890ABCDEF1234567890
   ```

#### Free vs Paid Shodan
- **Free tier**: 100 results per month - perfect for learning!
- **Paid**: More results, but not needed for class

✅ **Shodan key obtained! (or skipped)**

---

## Verification Checklist

Before moving on, check that you have:

### Docker Desktop:
- ✅ Docker Desktop installed and running (whale icon in system tray)
- ✅ `docker --version` command works in PowerShell
- ✅ `docker compose version` command works
- ✅ `docker run hello-world` shows success message

### API Keys:
- ✅ GitHub Personal Access Token saved (starts with `ghp_`)
- ✅ (Optional) Shodan API Key saved

### Files Created:
- ✅ You have a text file with your API keys saved somewhere safe

---

## Troubleshooting

### Docker Issues

**"WSL 2 installation is incomplete"**
- Run in PowerShell (as admin):
  ```powershell
  wsl --update
  wsl --set-default-version 2
  ```
- Restart Docker Desktop

**"Docker Desktop failed to start"**
1. Open Task Manager (Ctrl+Shift+Esc)
2. Look for "Docker Desktop" - End Task if running
3. Restart Docker Desktop from Start menu
4. Wait 2-3 minutes

**"Hardware assisted virtualization and data execution protection must be enabled in the BIOS"**
- You need to enable virtualization in your BIOS
- Restart computer → Press F2/F10/Del during startup (depends on your PC brand)
- Find "Virtualization Technology" or "Intel VT-x" / "AMD-V"
- Enable it, save, and exit

### GitHub Token Issues

**"Token not working"**
- Make sure you copied the entire token (should be 40+ characters)
- Make sure it starts with `ghp_`
- Create a new token if you lost the old one (you can delete the old one)

**"Can't find Developer settings"**
- Make sure you're logged in
- Settings → scroll down on LEFT sidebar (not top)
- It's near the very bottom

---

## What's Next?

Once everything above is complete and verified, let me know by saying:

**"Docker is running and I have my API keys ready"**

Then I'll:
1. Create the complete ReconFusion application structure
2. Show you how to add your API keys to the configuration
3. Start the application
4. Walk you through using it for your class project

---

## Quick Reference

### Starting Docker Desktop (each time you use ReconFusion)
1. Click Start menu
2. Type "Docker Desktop"
3. Click it and wait for "Docker Desktop is running" message

### Checking if Docker is Running
```powershell
docker ps
```
If this works without error, Docker is running!

---

**Take your time with each step. Once you're done, we'll build the ReconFusion application together!**

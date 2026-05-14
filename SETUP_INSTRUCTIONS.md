# ReconFusion Setup Instructions

## Prerequisites Setup (Complete Before Running the Application)

### 1. Docker Desktop Installation

#### Step 1: Install Docker Desktop for Windows

1. **Download Docker Desktop**
   - Visit: https://www.docker.com/products/docker-desktop/
   - Download the Windows installer (Docker Desktop for Windows)

2. **Install with WSL2 Backend**
   - Run the installer
   - During installation, ensure "Use WSL 2 instead of Hyper-V" is checked
   - Complete the installation and restart your computer if prompted

3. **Verify Installation**
   Open PowerShell and run:
   ```powershell
   docker --version
   docker compose version
   ```
   
   You should see version information for both commands.

4. **Test Docker is Running**
   ```powershell
   docker run hello-world
   ```
   
   If successful, you'll see a "Hello from Docker!" message.

#### Troubleshooting Docker

- **Docker Desktop won't start**: Ensure WSL2 is installed and updated
  ```powershell
  wsl --update
  wsl --set-default-version 2
  ```

- **Permission errors**: Make sure Docker Desktop is running and your user is in the "docker-users" group

### 2. API Keys Setup

#### GitHub Personal Access Token (Required for GitHub scanning module)

1. **Log in to GitHub**
   - Go to https://github.com and sign in

2. **Navigate to Settings**
   - Click your profile picture (top right)
   - Click "Settings"
   - Scroll down to "Developer settings" (left sidebar, near bottom)
   - Click "Personal access tokens" → "Tokens (classic)"

3. **Generate New Token**
   - Click "Generate new token (classic)"
   - Give it a name: "ReconFusion Scanner"
   - Set expiration: 90 days (or as needed for your class)
   - Select scopes:
     - ✅ `repo` (Full control of private repositories)
     - ✅ `read:org` (Read org and team membership)
   - Click "Generate token"

4. **Copy the Token**
   - **IMPORTANT**: Copy the token immediately (you won't see it again!)
   - Save it temporarily in a text file

#### Shodan API Key (Optional, for IoT/device search)

1. **Create Shodan Account**
   - Go to https://www.shodan.io/
   - Click "Sign Up" (free tier available)

2. **Get Your API Key**
   - After logging in, click your username (top right)
   - Click "My Account"
   - Copy your API key from the top of the page

### 3. Configuration

After obtaining your API keys, you'll add them to the `.env` file when you first run the application. The `.env.example` file will be created during installation with placeholders.

## Next Steps

Once Docker Desktop is running and you have your API keys:

1. Navigate to the `reconfusion` directory
2. Copy `.env.example` to `.env`:
   ```powershell
   Copy-Item .env.example .env
   ```
3. Edit `.env` and add your API keys
4. Start the application:
   ```powershell
   docker compose up -d
   ```

## Verification Checklist

Before proceeding, verify:
- ✅ Docker Desktop is installed and running
- ✅ `docker --version` works
- ✅ `docker compose version` works
- ✅ GitHub Personal Access Token obtained (starts with `ghp_`)
- ✅ (Optional) Shodan API key obtained

You're now ready to use ReconFusion!

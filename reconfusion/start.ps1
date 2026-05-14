# ReconFusion Quick Start Script
# This script starts the ReconFusion application

Write-Host "=" "=" 50
Write-Host "ReconFusion - Web Reconnaissance Platform"
Write-Host "=" "=" 50
Write-Host ""

# Check if Docker is running
Write-Host "[1/4] Checking Docker..."
try {
    docker ps > $null 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Docker is not running!" -ForegroundColor Red
        Write-Host "Please start Docker Desktop and try again." -ForegroundColor Yellow
        exit 1
    }
    Write-Host "✅ Docker is running" -ForegroundColor Green
} catch {
    Write-Host "❌ Docker is not installed or not in PATH" -ForegroundColor Red
    exit 1
}

# Check if .env exists
Write-Host "[2/4] Checking configuration..."
if (Test-Path ".env") {
    Write-Host "✅ Configuration file (.env) found" -ForegroundColor Green
} else {
    if (Test-Path ".env.example") {
        Write-Host "⚠️  Creating .env from .env.example..." -ForegroundColor Yellow
        Copy-Item ".env.example" ".env"
        Write-Host "✅ Created .env file" -ForegroundColor Green
        Write-Host ""
        Write-Host "⚠️  IMPORTANT: Edit .env and ensure required values are set!" -ForegroundColor Yellow
        Write-Host "   - DATABASE_URL"
        Write-Host "   - REDIS_URL"
        Write-Host "   - SECRET_KEY"
        Write-Host ""
        $continue = Read-Host "Have you added your API keys? (y/n)"
        if ($continue -ne "y") {
            Write-Host "Please edit .env and add your API keys, then run this script again."
            exit 0
        }
    } else {
        Write-Host "❌ .env.example not found!" -ForegroundColor Red
        exit 1
    }
}

# Start services
Write-Host "[3/4] Starting ReconFusion services..."
Write-Host ""
docker compose up -d

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✅ ReconFusion started successfully!" -ForegroundColor Green
    Write-Host ""
    Write-Host "[4/4] Waiting for services to be ready..."
    Start-Sleep -Seconds 10
    
    Write-Host ""
    Write-Host "=" "=" 50 -ForegroundColor Cyan
    Write-Host "🚀 ReconFusion is ready!" -ForegroundColor Green
    Write-Host "=" "=" 50 -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Access the application at:" -ForegroundColor White
    Write-Host "  👉 http://localhost:5173" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "API Documentation:" -ForegroundColor White
    Write-Host "  👉 http://localhost:8000/docs" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Useful commands:" -ForegroundColor White
    Write-Host "  View logs:    docker compose logs -f" -ForegroundColor Gray
    Write-Host "  Stop:         docker compose down" -ForegroundColor Gray
    Write-Host "  Restart:      docker compose restart" -ForegroundColor Gray
    Write-Host "  Status:       docker compose ps" -ForegroundColor Gray
    Write-Host ""
    Write-Host "Documentation:" -ForegroundColor White
    Write-Host "  Getting Started:    GETTING_STARTED.md" -ForegroundColor Gray
    Write-Host "  Full README:        README.md" -ForegroundColor Gray
    Write-Host ""
    
    # Open browser
    $openBrowser = Read-Host "Open browser now? (y/n)"
    if ($openBrowser -eq "y") {
        Start-Process "http://localhost:5173"
    }
    
} else {
    Write-Host ""
    Write-Host "❌ Failed to start services" -ForegroundColor Red
    Write-Host "Check the error messages above" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Common fixes:" -ForegroundColor White
    Write-Host "  - Ensure Docker Desktop is running"
    Write-Host "  - Check if ports 5173, 8000, 5432, 6379 are available"
    Write-Host "  - Try: docker compose down && docker compose up -d"
    exit 1
}

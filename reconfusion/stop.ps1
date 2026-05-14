# ReconFusion Stop Script
# This script stops the ReconFusion application

Write-Host "Stopping ReconFusion..." -ForegroundColor Yellow

docker compose down

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ ReconFusion stopped successfully" -ForegroundColor Green
    Write-Host ""
    Write-Host "Your data is preserved. Run 'start.ps1' to start again." -ForegroundColor Cyan
} else {
    Write-Host "❌ Error stopping services" -ForegroundColor Red
}

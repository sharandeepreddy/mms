# Quick Deployment Script for Windows PowerShell

Write-Host "🚀 Rotating Machine Fault Classification - Quick Deploy" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is running
Write-Host "Checking Docker..." -ForegroundColor Yellow
$dockerRunning = docker info 2>$null
if (-not $dockerRunning) {
    Write-Host "❌ Docker is not running. Please start Docker Desktop first." -ForegroundColor Red
    exit 1
}
Write-Host "✅ Docker is running" -ForegroundColor Green

# Check for GROQ_API_KEY
Write-Host ""
Write-Host "Checking environment variables..." -ForegroundColor Yellow
if (-not $env:GROQ_API_KEY) {
    Write-Host "⚠️  GROQ_API_KEY not set!" -ForegroundColor Yellow
    $apiKey = Read-Host "Enter your Groq API Key"
    $env:GROQ_API_KEY = $apiKey
}
Write-Host "✅ GROQ_API_KEY is set" -ForegroundColor Green

# Build and deploy
Write-Host ""
Write-Host "Building and deploying with Docker Compose..." -ForegroundColor Yellow
docker-compose up --build -d

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✅ Deployment successful!" -ForegroundColor Green
    Write-Host ""
    Write-Host "🌐 Access your application:" -ForegroundColor Cyan
    Write-Host "   Frontend: http://localhost:8501" -ForegroundColor White
    Write-Host "   Backend:  http://localhost:8000/docs" -ForegroundColor White
    Write-Host ""
    Write-Host "📊 View logs:" -ForegroundColor Cyan
    Write-Host "   docker-compose logs -f" -ForegroundColor White
    Write-Host ""
    Write-Host "🛑 Stop application:" -ForegroundColor Cyan
    Write-Host "   docker-compose down" -ForegroundColor White
} else {
    Write-Host ""
    Write-Host "❌ Deployment failed. Check the logs above." -ForegroundColor Red
}

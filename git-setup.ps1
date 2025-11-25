git init# Quick Git Setup and Push to GitHub

Write-Host "🚀 Git Setup for Render Deployment" -ForegroundColor Cyan
Write-Host ""

# Check if git is installed
$gitInstalled = Get-Command git -ErrorAction SilentlyContinue
if (-not $gitInstalled) {
    Write-Host "❌ Git is not installed!" -ForegroundColor Red
    Write-Host "Please install Git from: https://git-scm.com/download/win" -ForegroundColor Yellow
    exit 1
}

Write-Host "✅ Git is installed" -ForegroundColor Green
Write-Host ""

# Get GitHub username and repo name
$username = Read-Host "Enter your GitHub username"
$repoName = "rotor-ai-fault-detection"

Write-Host ""
Write-Host "Repository will be: https://github.com/$username/$repoName" -ForegroundColor Cyan
$confirm = Read-Host "Continue? (y/n)"

if ($confirm -ne "y") {
    Write-Host "Cancelled." -ForegroundColor Yellow
    exit 0
}

Write-Host ""
Write-Host "Setting up git repository..." -ForegroundColor Yellow

# Initialize git if not already done
if (-not (Test-Path ".git")) {
    git init
    Write-Host "✅ Git initialized" -ForegroundColor Green
}

# Add all files
git add .

# Commit
git commit -m "Initial commit - ML fault detection with RAG"

# Add remote
$remoteUrl = "https://github.com/$username/$repoName.git"
git remote remove origin 2>$null
git remote add origin $remoteUrl

# Push
Write-Host ""
Write-Host "Pushing to GitHub..." -ForegroundColor Yellow
Write-Host "You may need to enter your GitHub credentials" -ForegroundColor Cyan

git branch -M main
git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✅ Successfully pushed to GitHub!" -ForegroundColor Green
    Write-Host ""
    Write-Host "📋 Next Steps:" -ForegroundColor Cyan
    Write-Host "1. Go to https://dashboard.render.com/" -ForegroundColor White
    Write-Host "2. Click 'New +' → 'Web Service'" -ForegroundColor White
    Write-Host "3. Connect your GitHub repository" -ForegroundColor White
    Write-Host "4. Follow the steps in RENDER_DEPLOYMENT.md" -ForegroundColor White
    Write-Host ""
    Write-Host "Repository URL: https://github.com/$username/$repoName" -ForegroundColor Yellow
} else {
    Write-Host ""
    Write-Host "❌ Push failed. Please check your GitHub credentials." -ForegroundColor Red
    Write-Host "You may need to generate a Personal Access Token at:" -ForegroundColor Yellow
    Write-Host "https://github.com/settings/tokens" -ForegroundColor White
}

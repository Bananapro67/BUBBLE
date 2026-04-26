# Nexus-Prime Setup Script for Windows/WSL2

$ErrorActionPreference = "Stop"

Write-Host "Starting Nexus Prime Installation..." -ForegroundColor Cyan

# Check for Git
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "Git is not installed. Please install Git and try again." -ForegroundColor Red
    exit 1
}
Write-Host "✓ Git found" -ForegroundColor Green

# Check for Python
$PythonCmd = "python"
if (-not (Get-Command $PythonCmd -ErrorAction SilentlyContinue)) {
    Write-Host "Python is not installed. Please install Python 3.11+ and try again." -ForegroundColor Red
    exit 1
}

# Clone repository if not already in one
if (-not (Test-Path ".git")) {
    Write-Host "Cloning Nexus-Prime repository..." -ForegroundColor Yellow
    git clone https://github.com/Bananapro67/BUBBLE.git nexus-prime
    Set-Location nexus-prime
} else {
    Write-Host "✓ Already in a git repository" -ForegroundColor Green
}

# Set up Python virtual environment
Write-Host "Setting up Python virtual environment..." -ForegroundColor Yellow
& $PythonCmd -m venv venv
. .\venv\Scripts\Activate.ps1

# Install dependencies
Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
pip install --upgrade pip
pip install -r requirements.txt

# Launch the TUI Wizard
Write-Host "Installation complete! Launching Nexus-Prime Setup Wizard..." -ForegroundColor Green
$env:PYTHONPATH = "."
python nexus_prime/main.py

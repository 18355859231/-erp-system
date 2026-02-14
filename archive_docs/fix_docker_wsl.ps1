# Docker WSL Fix Script
# Run as Administrator

Write-Host "==================================" -ForegroundColor Cyan
Write-Host "Docker WSL Fix Script" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Step 1/4: Enable WSL..." -ForegroundColor Green
dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart

Write-Host ""
Write-Host "Step 2/4: Enable Virtual Machine Platform..." -ForegroundColor Green
dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart

Write-Host ""
Write-Host "Step 3/4: Enable Hyper-V..." -ForegroundColor Green
dism.exe /online /enable-feature /featurename:Microsoft-Hyper-V /all /norestart

Write-Host ""
Write-Host "Step 4/4: Update WSL..." -ForegroundColor Green
wsl --update

Write-Host ""
Write-Host "==================================" -ForegroundColor Cyan
Write-Host "Fix Complete!" -ForegroundColor Green
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "1. Restart your computer (REQUIRED!)" -ForegroundColor Yellow
Write-Host "2. After restart, launch Docker Desktop again" -ForegroundColor Yellow
Write-Host "3. If still having issues, visit https://aka.ms/wsl2kernel" -ForegroundColor Yellow
Write-Host ""
Read-Host "Press Enter to exit"

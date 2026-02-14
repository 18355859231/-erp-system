# Project Cleanup Script

Write-Host "==================================" -ForegroundColor Cyan
Write-Host "Project Cleanup" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""

# Create archive folder
$archiveFolder = "archive_docs"
if (-not (Test-Path $archiveFolder)) {
    New-Item -ItemType Directory -Path $archiveFolder | Out-Null
    Write-Host "Created archive folder: $archiveFolder" -ForegroundColor Green
}

# Files to archive
$filesToArchive = @(
    "CURRENT_SITUATION_SUMMARY.md",
    "DATABASE_FIELD_COMPARISON.md",
    "DOCKER_INSTALLATION_GUIDE.md",
    "NEXT_STEPS_DATABASE_VERIFICATION.md",
    "TEST_REPORT.md",
    "UPDATE_SUMMARY.md",
    "fix_docker_wsl.ps1",
    "DOCKER_FIX_COMMANDS.txt",
    "DOCKER_CHANGE_LOCATION.md",
    "cleanup_project.ps1"
)

Write-Host ""
Write-Host "Archiving temporary documents..." -ForegroundColor Yellow

$count = 0
foreach ($file in $filesToArchive) {
    if (Test-Path $file) {
        Move-Item -Path $file -Destination $archiveFolder -Force
        Write-Host "  Archived: $file" -ForegroundColor Gray
        $count++
    }
}

Write-Host ""
Write-Host "==================================" -ForegroundColor Cyan
Write-Host "Cleanup Complete!" -ForegroundColor Green
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Archived $count files to $archiveFolder/" -ForegroundColor Cyan
Write-Host "You can delete this folder if needed" -ForegroundColor Cyan
Write-Host ""

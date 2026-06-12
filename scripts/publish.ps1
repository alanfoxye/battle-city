# Publish battle-city to GitHub (run after: gh auth login)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

gh auth status
if ($LASTEXITCODE -ne 0) {
    Write-Host "Run: gh auth login"
    exit 1
}

gh repo create battle-city --public --source=. --remote=origin --push
Write-Host "Done. Open: https://github.com/$(gh api user -q .login)/battle-city"

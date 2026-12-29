param(
    [switch]$SkipEnv
)

$ErrorActionPreference = "Stop"

function Test-Command {
    param([string]$Name)
    $cmd = Get-Command $Name -ErrorAction SilentlyContinue
    return $null -ne $cmd
}

Write-Host "== Zhihang bootstrap check =="

$checks = @(
    @{ Name = "git"; Required = $true },
    @{ Name = "python"; Required = $true },
    @{ Name = "node"; Required = $true },
    @{ Name = "npm.cmd"; Required = $false },
    @{ Name = "docker"; Required = $false }
)

foreach ($check in $checks) {
    $ok = Test-Command $check.Name
    if ($ok) {
        Write-Host "[OK] $($check.Name)"
    } elseif ($check.Required) {
        Write-Host "[MISSING] $($check.Name) is required" -ForegroundColor Red
    } else {
        Write-Host "[OPTIONAL] $($check.Name) not found" -ForegroundColor Yellow
    }
}

if (-not $SkipEnv) {
    if ((Test-Path ".env") -eq $false -and (Test-Path ".env.example")) {
        Copy-Item ".env.example" ".env"
        Write-Host "[OK] Created .env from .env.example"
    } elseif (Test-Path ".env") {
        Write-Host "[OK] .env already exists"
    } else {
        Write-Host "[WARN] .env.example not found"
    }
}

Write-Host ""
Write-Host "Next:"
Write-Host "1. Confirm your Gitee Issue number before committing."
Write-Host "2. Work under algorithms/recommendation/learning/."
Write-Host "3. Open an MR to develop after local self-test passes."

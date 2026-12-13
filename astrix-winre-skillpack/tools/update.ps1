# tools/update.ps1
# One-touch PowerShell wrapper for tools/update_pack.py (Windows PowerShell 5.1 & PowerShell 7+ compatible)
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

$ToolsDir = $PSScriptRoot
$PackRoot = Split-Path -Parent $ToolsDir
$Script   = Join-Path $ToolsDir "update_pack.py"

function Resolve-WorkingPython {
    $candidates = @(
        "$env:LOCALAPPDATA\Python\bin\python.exe"
    )
    $pyCores = Get-ChildItem "$env:LOCALAPPDATA\Python\pythoncore-*\python.exe" -ErrorAction SilentlyContinue | Sort-Object FullName -Descending
    foreach ($p in $pyCores) { $candidates += $p.FullName }
    $progPys = Get-ChildItem "$env:LOCALAPPDATA\Programs\Python\Python*\python.exe", "C:\Python*\python.exe", "C:\Program Files\Python*\python.exe" -ErrorAction SilentlyContinue | Sort-Object FullName -Descending
    foreach ($p in $progPys) { $candidates += $p.FullName }

    foreach ($cmd in @("python", "py")) {
        $found = Get-Command $cmd -ErrorAction SilentlyContinue
        if ($found -and $found.Source -and ($found.Source -notmatch "WindowsApps")) { $candidates += $found.Source }
    }

    foreach ($exe in $candidates) {
        if ($exe -and (Test-Path $exe)) {
            try {
                $null = & $exe --version 2>$null
                if ($LASTEXITCODE -eq 0) { return $exe }
            } catch {}
        }
    }
    return $null
}

# Normalize both PowerShell style (-Note "..." -SkipUpstream -Force -DryRun -Bump minor)
# and Python CLI style (--note "..." --skip-upstream --force --dry-run --bump minor)
$PyArgs = New-Object System.Collections.Generic.List[string]
$idx = 0
while ($idx -lt $args.Count) {
    $rawTok = [string]$args[$idx]
    $lowTok = $rawTok.ToLowerInvariant()

    if ($lowTok -in @("-note", "--note")) {
        $PyArgs.Add("--note")
        if ($idx + 1 -lt $args.Count) {
            $idx++
            $PyArgs.Add([string]$args[$idx])
        }
    } elseif ($lowTok.StartsWith("--note=") -or $lowTok.StartsWith("-note:")) {
        $PyArgs.Add("--note")
        $PyArgs.Add($rawTok.Substring($rawTok.IndexOfAny(@('=', ':')) + 1))
    } elseif ($lowTok -in @("-bump", "--bump")) {
        $PyArgs.Add("--bump")
        if ($idx + 1 -lt $args.Count) {
            $idx++
            $PyArgs.Add([string]$args[$idx])
        }
    } elseif ($lowTok.StartsWith("--bump=") -or $lowTok.StartsWith("-bump:")) {
        $PyArgs.Add("--bump")
        $PyArgs.Add($rawTok.Substring($rawTok.IndexOfAny(@('=', ':')) + 1))
    } elseif ($lowTok -in @("-root", "--root")) {
        $PyArgs.Add("--root")
        if ($idx + 1 -lt $args.Count) {
            $idx++
            $PyArgs.Add([string]$args[$idx])
        }
    } elseif ($lowTok -in @("-skipupstream", "--skip-upstream")) {
        $PyArgs.Add("--skip-upstream")
    } elseif ($lowTok -in @("-force", "--force")) {
        $PyArgs.Add("--force")
    } elseif ($lowTok -in @("-dryrun", "--dry-run")) {
        $PyArgs.Add("--dry-run")
    } elseif ($lowTok -in @("-help", "--help", "-h", "-?")) {
        $PyArgs.Add("--help")
    } else {
        $PyArgs.Add($rawTok)
    }
    $idx++
}

$PythonExe = Resolve-WorkingPython
if (-not $PythonExe) {
    Write-Host "[ERROR] Khong tim thay Python 3 kha dung tren may." -ForegroundColor Red
    exit 1
}

Push-Location $PackRoot
try {
    & $PythonExe $Script @PyArgs
    exit $LASTEXITCODE
} finally {
    Pop-Location
}

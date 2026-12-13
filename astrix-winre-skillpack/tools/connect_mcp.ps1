# connect_mcp.ps1
# Script 1 cham ket noi App RE that & quan ly goi di dong MCP-Server-Tool (chuyen sang o D:\MCP-Server-Tool van ket noi 100%)
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

$PackRoot = Split-Path -Parent $PSScriptRoot
$Script   = Join-Path $PSScriptRoot "connect_mcp_apps.py"

function Resolve-WorkingPython {
    $candidates = @("$env:LOCALAPPDATA\Python\bin\python.exe")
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

$PyArgs = New-Object System.Collections.Generic.List[string]
$i = 0
while ($i -lt $args.Count) {
    $raw = [string]$args[$i]
    $low = $raw.ToLowerInvariant()

    if ($low -in @("-app", "--app")) {
        $PyArgs.Add("--app"); if ($i + 1 -lt $args.Count) { $i++; $PyArgs.Add([string]$args[$i]) }
    } elseif ($low -in @("-setpath", "--set-path")) {
        $PyArgs.Add("--set-path"); if ($i + 1 -lt $args.Count) { $i++; $PyArgs.Add([string]$args[$i]) }
    } elseif ($low -in @("-settoolsroot", "--set-tools-root")) {
        $PyArgs.Add("--set-tools-root"); if ($i + 1 -lt $args.Count) { $i++; $PyArgs.Add([string]$args[$i]) }
    } elseif ($low -in @("-setupstream", "--set-upstream")) {
        $PyArgs.Add("--set-upstream"); if ($i + 1 -lt $args.Count) { $i++; $PyArgs.Add([string]$args[$i]) }
    } elseif ($low -in @("-binary", "--binary")) {
        $PyArgs.Add("--binary"); if ($i + 1 -lt $args.Count) { $i++; $PyArgs.Add([string]$args[$i]) }
    } elseif ($low -in @("-wait", "--wait")) {
        $PyArgs.Add("--wait"); if ($i + 1 -lt $args.Count) { $i++; $PyArgs.Add([string]$args[$i]) }
    } elseif ($low -in @("-mergeto", "--merge-to")) {
        $PyArgs.Add("--merge-to"); if ($i + 1 -lt $args.Count) { $i++; $PyArgs.Add([string]$args[$i]) }
    } elseif ($low -in @("-downloadtools", "--download-tools")) {
        $PyArgs.Add("--download-tools")
    } elseif ($low -in @("-setup", "--setup")) {
        $PyArgs.Add("--setup")
    } elseif ($low -in @("-launch", "--launch")) {
        $PyArgs.Add("--launch")
    } elseif ($low -in @("-handshake", "--handshake")) {
        $PyArgs.Add("--handshake")
    } elseif ($low -in @("-exportconfig", "--export-config")) {
        $PyArgs.Add("--export-config")
    } elseif ($low -in @("-status", "--status")) {
        $PyArgs.Add("--status")
    } elseif ($low -in @("-json", "--json")) {
        $PyArgs.Add("--json")
    } elseif ($low -in @("-help", "--help", "-h", "-?")) {
        $PyArgs.Add("--help")
    } else {
        $PyArgs.Add($raw)
    }
    $i++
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

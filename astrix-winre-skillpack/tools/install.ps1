# install.ps1
# Chay install.py tu dong bo qua loi Microsoft Store Python Alias tren Windows 11
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

$PackRoot = Split-Path -Parent $PSScriptRoot
$Script   = Join-Path $PackRoot "install.py"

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
    if ($low -in @("-target", "--target")) {
        $PyArgs.Add("--target"); if ($i + 1 -lt $args.Count) { $i++; $PyArgs.Add([string]$args[$i]) }
    } elseif ($low -in @("-dryrun", "--dry-run")) {
        $PyArgs.Add("--dry-run")
    } elseif ($low -in @("-check", "--check")) {
        $PyArgs.Add("--check")
    } elseif ($low -in @("-uninstall", "--uninstall")) {
        $PyArgs.Add("--uninstall")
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
    $rc = $LASTEXITCODE
    if ($rc -eq 0 -and ($PyArgs -notcontains "--check") -and ($PyArgs -notcontains "--uninstall")) {
        $CompScript = Join-Path $PackRoot "install_companion_skills.py"
        if (Test-Path $CompScript) {
            & $PythonExe $CompScript @PyArgs
        }
    }
    exit $rc
} finally {
    Pop-Location
}

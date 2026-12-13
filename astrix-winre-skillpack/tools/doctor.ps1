# doctor.ps1
# Chay tools/doctor.py tu dong bo qua loi Microsoft Store Python Alias tren Windows 11
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

$PackRoot = Split-Path -Parent $PSScriptRoot
$Script   = Join-Path $PSScriptRoot "doctor.py"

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

$PythonExe = Resolve-WorkingPython
if (-not $PythonExe) {
    Write-Host "[ERROR] Khong tim thay Python 3 kha dung tren may." -ForegroundColor Red
    exit 1
}

Push-Location $PackRoot
try {
    & $PythonExe $Script @args
    exit $LASTEXITCODE
} finally {
    Pop-Location
}

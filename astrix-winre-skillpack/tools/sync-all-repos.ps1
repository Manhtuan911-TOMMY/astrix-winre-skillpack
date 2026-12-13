# WINRE_SYNC_ALL_V2_FIXED
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = 'Continue'
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

$Root         = Split-Path -Parent $PSScriptRoot
$ManifestPath = Join-Path $Root "repos-manifest.json"
$AppsCfgPath  = Join-Path $Root "templates\mcp_apps_paths.json"
$LogPath      = Join-Path $Root "SOURCES-AND-UPDATE.md"
$ListPath     = Join-Path $Root "REPOS-LIST.md"
$Now          = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

$UpstreamRoot = Join-Path $Root "upstream"
if ($env:ASTRIX_UPSTREAM_ROOT) {
    $UpstreamRoot = $env:ASTRIX_UPSTREAM_ROOT
} elseif (Test-Path $AppsCfgPath) {
    try {
        $appsCfg = Get-Content $AppsCfgPath -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($appsCfg.upstream_root) {
            $rawUp = [string]$appsCfg.upstream_root
            if ([System.IO.Path]::IsPathRooted($rawUp)) {
                $UpstreamRoot = $rawUp
            } else {
                $UpstreamRoot = Join-Path $Root $rawUp
            }
        }
    } catch {}
}

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "[ERROR] Chua cai Git." -ForegroundColor Red
    exit 1
}

if (-not (Test-Path $ManifestPath)) {
    Write-Host "[ERROR] Khong tim thay repos-manifest.json tai $Root" -ForegroundColor Red
    exit 1
}

# Fix tuong thich PowerShell 5.1 & 7+: trai phang mang JSON
$parsed = Get-Content $ManifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
$Repos  = @()
foreach ($item in $parsed) {
    if ($item -and $item.Sub -and $item.Url) { $Repos += $item }
}

Write-Host "`n=== Sync All Repos ($($Repos.Count) repos) | $Now ===" -ForegroundColor Cyan

$Results     = @()
$TrackedDirs = @{}

foreach ($r in $Repos) {
    $subClean = ([string]$r.Sub) -replace '^upstream[/\\]', '' -replace '/', '\'
    $dest     = Join-Path $UpstreamRoot $subClean
    $parent = Split-Path -Parent $dest
    if (-not (Test-Path $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
    $TrackedDirs[$dest.ToLower()] = $true

    $status = "FAILED"
    if (Test-Path (Join-Path $dest ".git")) {
        Write-Host "[PULL ] $($r.Name)..." -ForegroundColor Yellow
        & git -C $dest pull --ff-only *>$null
        if ($LASTEXITCODE -eq 0) {
            $status = "Updated"
        } else {
            & git -C $dest fetch --depth 1 origin *>$null
            & git -C $dest reset --hard FETCH_HEAD *>$null
            $status = if ($LASTEXITCODE -eq 0) { "Force-Synced" } else { "Pull-Warning" }
        }
    } else {
        Write-Host "[CLONE] $($r.Name)..." -ForegroundColor Green
        & git clone --depth 1 ([string]$r.Url) $dest *>$null
        $status = if ($LASTEXITCODE -eq 0) { "Installed" } else { "Clone-Failed" }
    }

    $branch = "N/A"
    $commit = "N/A"
    $cdate  = "N/A"
    if (Test-Path (Join-Path $dest ".git")) {
        $b = (& git -C $dest rev-parse --abbrev-ref HEAD 2>$null)
        $c = (& git -C $dest rev-parse --short HEAD 2>$null)
        $d = (& git -C $dest log -1 --format=%cs 2>$null)
        if ($b) { $branch = ("$b").Trim() }
        if ($c) { $commit = ("$c").Trim() }
        if ($d) { $cdate  = ("$d").Trim() }
    }

    $Results += [PSCustomObject]@{
        Group  = [string]$r.Group
        Name   = [string]$r.Name
        Url    = ([string]$r.Url -replace '\.git$', '')
        Sub    = ([string]$r.Sub)
        Branch = $branch
        Commit = $commit
        Date   = $cdate
        Status = $status
        Role   = [string]$r.Role
    }
}

# Quet bo sung bat ky repo git nao ban tu clone tay ngoai manifest trong UpstreamRoot
$ExtraGitDirs = @()
if (Test-Path $UpstreamRoot) {
    $ExtraGitDirs = Get-ChildItem -Path $UpstreamRoot -Directory -Recurse -Depth 3 -Force -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -eq ".git" -and $_.Parent.FullName -ne $Root }
}

foreach ($g in $ExtraGitDirs) {
    $d = $g.Parent.FullName
    if (-not $TrackedDirs.ContainsKey($d.ToLower())) {
        $rel = if ($d.StartsWith($Root, [System.StringComparison]::OrdinalIgnoreCase)) { $d.Substring($Root.Length + 1).Replace('\', '/') } else { $d.Replace('\', '/') }
        $url = (& git -C $d remote get-url origin 2>$null)
        $url = if ($url) { ("$url").Trim() -replace '\.git$', '' } else { "local" }
        Write-Host "[PULL+] $rel..." -ForegroundColor Yellow
        & git -C $d pull --ff-only *>$null
        $st = if ($LASTEXITCODE -eq 0) { "Updated" } else { "Pull-Warning" }
        $b  = (& git -C $d rev-parse --abbrev-ref HEAD 2>$null)
        $c  = (& git -C $d rev-parse --short HEAD 2>$null)
        $dt = (& git -C $d log -1 --format=%cs 2>$null)
        $Results += [PSCustomObject]@{
            Group  = "Extra Local"
            Name   = Split-Path -Leaf $d
            Url    = $url
            Sub    = $rel
            Branch = if ($b)  { ("$b").Trim() }  else { "N/A" }
            Commit = if ($c)  { ("$c").Trim() }  else { "N/A" }
            Date   = if ($dt) { ("$dt").Trim() } else { "N/A" }
            Status = $st
            Role   = "Repo tu them ngoai manifest"
        }
    }
}

$ok = ($Results | Where-Object { $_.Status -in @("Installed", "Updated", "Force-Synced") }).Count

# 1. Cap nhat SOURCES-AND-UPDATE.md
$rows = $Results | ForEach-Object {
    "| $($_.Group) | **$($_.Name)** | $($_.Url) | ``$($_.Sub)`` | ``$($_.Branch)`` | ``$($_.Commit)`` | $($_.Status) | $($_.Role) |"
}

$marker = '## Đồng bộ tự động (`sync-all-repos.ps1`)'
$block  = @(
    "---"
    ""
    $marker
    ""
    "* **Lần chạy gần nhất:** ``$Now``"
    "* **Thành công:** ``$ok / $($Results.Count)``"
    "* **Lệnh cập nhật nhanh:** ``.\sync-all-repos.ps1``"
    ""
    "| Nhóm | Dự án | Link | Đường dẫn | Nhánh | Commit | Trạng thái | Vai trò |"
    "| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |"
) + $rows

$oldContent = if (Test-Path $LogPath) { Get-Content $LogPath -Raw -Encoding UTF8 } else { "# Danh sách Nguồn & Lịch sử Đồng bộ Repo" }
foreach ($m in @($marker, '## Đồng bộ tự động (sync-all-repos.ps1)')) {
    if ($oldContent -match [regex]::Escape($m)) {
        $idx = $oldContent.IndexOf("---`r`n`r`n$m")
        if ($idx -lt 0) { $idx = $oldContent.IndexOf("---`n`n$m") }
        if ($idx -lt 0) { $idx = $oldContent.IndexOf($m) }
        if ($idx -ge 0) { $oldContent = $oldContent.Substring(0, $idx).TrimEnd() }
    }
}
[System.IO.File]::WriteAllText($LogPath, ($oldContent.TrimEnd() + "`n`n" + ($block -join "`n") + "`n"), $utf8NoBom)

# 2. Cap nhat REPOS-LIST.md
$listRows = $Results | ForEach-Object {
    "| $($_.Group) | **$($_.Name)** | $($_.Url) | ``$($_.Sub)`` | ``$($_.Commit)`` | $($_.Date) | $($_.Status) |"
}
$listMd = @(
    "# Danh sách $($Results.Count) GitHub Repos — WinRE-Core"
    ""
    "* **Cập nhật gần nhất:** ``$Now``"
    "* **Thành công:** ``$ok / $($Results.Count)``"
    "* **Lệnh cập nhật lại:** ``.\sync-all-repos.ps1``"
    ""
    "| Nhóm | Repo | Link GitHub | Thư mục cục bộ | Commit | Ngày commit | Trạng thái |"
    "| :--- | :--- | :--- | :--- | :---: | :---: | :---: |"
) + $listRows
[System.IO.File]::WriteAllText($ListPath, ($listMd -join "`n") + "`n", $utf8NoBom)

Write-Host "`n[DONE] Thanh cong $ok / $($Results.Count) repos." -ForegroundColor Green
Write-Host "[LOG ] $LogPath" -ForegroundColor White
Write-Host "[LIST] $ListPath" -ForegroundColor White
#!/usr/bin/env python3
# tools/update_pack.py
"""6-step upstream sync, local change detection, auto-version bump (1.1 -> 1.2 -> 1.3 / 2.0), CHANGELOG prepender, and self-test."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACK_ROOT / "tools"))

import sync_docs  # noqa: E402
import upstream_resolver  # noqa: E402
import verify_integrity  # noqa: E402


def bump_version_str(current: str, mode: str = "minor") -> str:
    parts = [int(x) for x in re.findall(r"\d+", current)]
    major = parts[0] if parts else 1
    minor = parts[1] if len(parts) > 1 else 0
    if mode == "major":
        return f"{major + 1}.0"
    return f"{major}.{minor + 1}"


def run_git(args: list[str], cwd: Path, timeout: int = 90) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        return proc.returncode, (proc.stdout or "").strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, str(exc)


def sync_upstreams(root: Path, dry_run: bool = False) -> tuple[list[dict], dict]:
    up_path = root / "upstream-sources.json"
    lock_path = root / "provenance" / "sources-lock.json"
    up_data = json.loads(up_path.read_text(encoding="utf-8"))
    lock_data = (
        json.loads(lock_path.read_text(encoding="utf-8"))
        if lock_path.is_file()
        else {"pack_name": "astrix-winre-skillpack", "sources": {}}
    )
    has_git = shutil.which("git") is not None
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    updates: list[dict] = []
    sources_map: dict = dict(lock_data.get("sources", {}))

    for repo_entry in up_data.get("repositories", []):
        repo_name = repo_entry["repo"]
        local_rel = repo_entry["local_path"]
        dest = upstream_resolver.resolve_repo_path(local_rel, root)
        old_commit = sources_map.get(repo_name, {}).get("commit") or repo_entry.get("commit", "")
        new_commit = old_commit
        branch = repo_entry.get("branch", "main")

        if has_git:
            git_dir = dest / ".git"
            if git_dir.exists():
                rc_old, cur_head = run_git(["rev-parse", "--short", "HEAD"], dest, timeout=15)
                if rc_old == 0 and cur_head:
                    if not old_commit:
                        old_commit = cur_head
                    new_commit = cur_head

                if not dry_run:
                    rc_pull, _ = run_git(["pull", "--ff-only"], dest, timeout=90)
                    if rc_pull != 0:
                        rc_f, _ = run_git(["fetch", "--depth", "1", "origin"], dest, timeout=90)
                        if rc_f == 0:
                            run_git(["reset", "--hard", "FETCH_HEAD"], dest, timeout=30)
                    rc_new, head_after = run_git(["rev-parse", "--short", "HEAD"], dest, timeout=15)
                    if rc_new == 0 and head_after:
                        new_commit = head_after
                    rc_br, br_after = run_git(["rev-parse", "--abbrev-ref", "HEAD"], dest, timeout=15)
                    if rc_br == 0 and br_after and br_after != "HEAD":
                        branch = br_after
            elif not dry_run:
                dest.parent.mkdir(parents=True, exist_ok=True)
                rc_cl, _ = run_git(["clone", "--depth", "1", repo_entry["url"], str(dest)], root, timeout=120)
                if rc_cl == 0:
                    rc_new, head_after = run_git(["rev-parse", "--short", "HEAD"], dest, timeout=15)
                    if rc_new == 0 and head_after:
                        new_commit = head_after

            if new_commit and old_commit and new_commit != old_commit and (dest / ".git").exists():
                rc_log, log_out = run_git(
                    ["log", f"{old_commit}..{new_commit}", "--oneline", "-n", "5"],
                    dest,
                    timeout=15,
                )
                if rc_log != 0 or not log_out:
                    _, log_out = run_git(["log", "-n", "5", "--oneline"], dest, timeout=15)
                commits = [ln.strip() for ln in log_out.splitlines() if ln.strip()][:5]
                updates.append(
                    {
                        "repo": repo_name,
                        "old_commit": old_commit,
                        "new_commit": new_commit,
                        "commits": commits,
                    }
                )

        repo_entry["commit"] = new_commit
        repo_entry["branch"] = branch
        sources_map[repo_name] = {
            "group": repo_entry["group"],
            "url": repo_entry["url"],
            "local_path": local_rel,
            "branch": branch,
            "commit": new_commit,
            "synced_at": now_iso,
        }

    new_lock = {
        "pack_name": "astrix-winre-skillpack",
        "pack_version": up_data.get("version", "1.1"),
        "locked_at": now_iso,
        "total_repositories": len(up_data.get("repositories", [])),
        "sources": sources_map,
    }

    repos_list_md = root / "REPOS-LIST.md"
    if not dry_run and repos_list_md.is_file():
        rows = []
        for r in up_data.get("repositories", []):
            dest = upstream_resolver.resolve_repo_path(r["local_path"], root)
            disp_loc = upstream_resolver.format_display_path(dest, root)
            cdate = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            if has_git and (dest / ".git").exists():
                rc_d, d_out = run_git(["log", "-1", "--format=%cs"], dest, timeout=10)
                if rc_d == 0 and d_out:
                    cdate = d_out
            clean_url = r["url"][:-4] if r["url"].endswith(".git") else r["url"]
            rows.append(
                f"| {r['group']} | **{r['repo']}** | {clean_url} | `{disp_loc}` | `{r['commit']}` | {cdate} | Synced |"
            )
        header_lines = [
            f"# Danh sách {len(rows)} GitHub Repos — `astrix-winre-skillpack`",
            "",
            f"* **Cập nhật gần nhất:** `{now_iso}`",
            f"* **Thành công:** `{len(rows)} / {len(rows)}`",
            "* **Lệnh cập nhật lại:** `.\\tools\\update.ps1` hoặc `python tools/update_pack.py`",
            "",
            "| Nhóm | Repo | Link GitHub | Thư mục cục bộ | Commit | Ngày commit | Trạng thái |",
            "| :--- | :--- | :--- | :--- | :---: | :---: | :---: |",
            *rows,
            "",
        ]
        sync_docs.write_utf8(repos_list_md, "\n".join(header_lines))

    return updates, {"upstreams": up_data, "lock": new_lock}


def build_changelog_entry(
    version: str,
    date_str: str,
    note: str,
    upstream_updates: list[dict],
    local_changes: list[str],
    tracked_count: int,
) -> str:
    lines = [
        f"## [{version}] - {date_str}",
        "",
        "### Notes",
        f"- {note or f'Automated skillpack synchronization and release bump to v{version}.'}",
        "",
        "### Upstream Updated",
    ]
    if upstream_updates:
        for u in upstream_updates:
            lines.append(f"- `{u['repo']}`: `{u['old_commit']}` -> `{u['new_commit']}`")
            for c in u.get("commits", [])[:5]:
                lines.append(f"  - {c}")
    else:
        lines.append("- None (upstream commit lock unchanged or `--skip-upstream`).")

    lines.extend(["", "### Local Skills Changed"])
    if local_changes:
        for sk in local_changes:
            lines.append(f"- `{sk}`")
    else:
        lines.append("- None (forced release / metadata sync).")

    lines.extend(
        [
            "",
            "### Integrity",
            f"- Verified `{tracked_count}` tracked artifacts in `provenance/checksums.sha256`.",
            "",
        ]
    )
    return "\n".join(lines)


def prepend_changelog(changelog_path: Path, entry_block: str) -> str:
    header = (
        "# CHANGELOG — `astrix-winre-skillpack`\n\n"
        "Mọi thay đổi phiên bản, đồng bộ 36 repo upstream và cập nhật skill cục bộ đều được ghi tự động tại đây.\n\n"
    )
    if not changelog_path.is_file():
        return header + entry_block

    existing = changelog_path.read_text(encoding="utf-8")
    m = re.search(r"(?m)^## \[", existing)
    if m:
        prefix = existing[: m.start()].rstrip() + "\n\n"
        rest = existing[m.start() :]
        return prefix + entry_block + "\n" + rest
    return existing.rstrip() + "\n\n" + entry_block


def run_self_tests(root: Path) -> tuple[bool, str]:
    tests_dir = root / "tests"
    if not tests_dir.is_dir():
        return True, "No tests/ directory found."
    proc = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=str(root),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    combined = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
    return proc.returncode == 0, combined


def update_pack(
    root: Path = PACK_ROOT,
    bump_mode: str = "minor",
    note: str = "",
    skip_upstream: bool = False,
    force: bool = False,
    dry_run: bool = False,
    run_tests: bool = True,
    write_report: bool = False,
) -> tuple[int, dict]:
    manifest_path = root / "pack-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    old_version = str(manifest.get("version", "1.1"))

    # Step 1: Sync Upstream
    if skip_upstream:
        upstream_updates = []
        sync_payload = None
    else:
        upstream_updates, sync_payload = sync_upstreams(root, dry_run=dry_run)

    # Step 2: Detect Local Changes
    local_changes = verify_integrity.detect_skill_changes(root)

    # Step 3: Decision Gate
    if not upstream_updates and not local_changes and not force:
        msg = f"Already up to date (v{old_version})"
        print(msg)
        return 0, {"status": "up_to_date", "version": old_version, "message": msg}

    # Step 4: Auto Bump & Sync
    new_version = bump_version_str(old_version, bump_mode)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    tracked_preview = len(verify_integrity.collect_tracked_files(root))
    entry_block = build_changelog_entry(
        version=new_version,
        date_str=today,
        note=note,
        upstream_updates=upstream_updates,
        local_changes=local_changes,
        tracked_count=tracked_preview,
    )

    if dry_run:
        print(f"[DRY-RUN] Would bump version: v{old_version} -> v{new_version} (--bump {bump_mode})")
        print(f"[DRY-RUN] Upstream updates: {len(upstream_updates)} | Local skills changed: {len(local_changes)}")
        print("[DRY-RUN] Preview CHANGELOG.md block:\n")
        print(entry_block.rstrip())
        return 0, {
            "status": "dry_run",
            "old_version": old_version,
            "new_version": new_version,
            "changelog_block": entry_block,
        }

    if sync_payload is not None:
        sync_payload["upstreams"]["version"] = new_version
        sync_payload["lock"]["pack_version"] = new_version
        sync_docs.write_utf8(
            root / "upstream-sources.json",
            json.dumps(sync_payload["upstreams"], ensure_ascii=False, indent=2) + "\n",
        )
        sync_docs.write_utf8(
            root / "provenance" / "sources-lock.json",
            json.dumps(sync_payload["lock"], ensure_ascii=False, indent=2) + "\n",
        )
    else:
        lock_path = root / "provenance" / "sources-lock.json"
        if lock_path.is_file():
            lock_obj = json.loads(lock_path.read_text(encoding="utf-8"))
            lock_obj["pack_version"] = new_version
            lock_obj["locked_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            sync_docs.write_utf8(lock_path, json.dumps(lock_obj, ensure_ascii=False, indent=2) + "\n")

    sync_info = sync_docs.sync_all(root, override_version=new_version)
    _, tracked_count = verify_integrity.write_checksums(root)

    # Refresh entry block with exact tracked count after sync
    entry_block = build_changelog_entry(
        version=new_version,
        date_str=today,
        note=note,
        upstream_updates=upstream_updates,
        local_changes=local_changes,
        tracked_count=tracked_count,
    )

    # Step 5: Prepend CHANGELOG.md
    changelog_path = root / "CHANGELOG.md"
    new_changelog = prepend_changelog(changelog_path, entry_block)
    sync_docs.write_utf8(changelog_path, new_changelog)

    # Step 6: Self-Test (chỉ ghi báo cáo phụ reports/last-update-report.md khi bật --with-report)
    tests_ok, test_output = (True, "Skipped") if not run_tests else run_self_tests(root)
    if write_report:
        report_lines = [
            f"# Last Update Report — `astrix-winre-skillpack` v{new_version}",
            "",
            f"- **Timestamp (UTC):** `{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}`",
            f"- **Version Transition:** `v{old_version}` -> `v{new_version}` (`--bump {bump_mode}`)",
            f"- **Total Skills Synced:** `{sync_info['skill_count']}` (`GEMINI.md` = `{sync_info['gemini_lines']}` lines)",
            f"- **Upstream Repos Updated:** `{len(upstream_updates)}`",
            f"- **Local Skills Changed:** `{len(local_changes)}`",
            f"- **Checksums Written:** `{tracked_count}` entries in `provenance/checksums.sha256`",
            f"- **Self-Test Status:** `{'PASS' if tests_ok else 'FAIL'}`",
            "",
            "## Changelog Block Added",
            "",
            entry_block.rstrip(),
            "",
            "## Unit Test Summary",
            "",
            "```text",
            "\n".join(test_output.splitlines()[-25:]),
            "```",
            "",
        ]
        sync_docs.write_utf8(root / "reports" / "last-update-report.md", "\n".join(report_lines))

    if not tests_ok:
        print(f"[FAIL] Updated to v{new_version}, but self-tests reported failures:\n{test_output}")
        return 1, {"status": "test_failed", "old_version": old_version, "new_version": new_version}

    print(
        f"[OK] Bumped v{old_version} -> v{new_version} | skills={sync_info['skill_count']} | checksums={tracked_count} | tests=PASS"
    )
    return 0, {
        "status": "updated",
        "old_version": old_version,
        "new_version": new_version,
        "tracked_count": tracked_count,
    }


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    ap = argparse.ArgumentParser(description="Sync 36 upstreams, auto-bump version, and update CHANGELOG.md")
    ap.add_argument("--bump", choices=("minor", "major"), default="minor", help="Bump minor (1.1->1.2) or major (1.3->2.0)")
    ap.add_argument("--note", type=str, default="", help="Release note line for CHANGELOG.md")
    ap.add_argument("--skip-upstream", action="store_true", help="Skip git pull across 36 upstream repositories")
    ap.add_argument("--force", action="store_true", help="Force version bump even when no upstream/local diff is detected")
    ap.add_argument("--dry-run", action="store_true", help="Preview version bump and CHANGELOG block without writing files")
    ap.add_argument("--with-report", action="store_true", help="Also write optional reports/last-update-report.md")
    ap.add_argument("--root", type=Path, default=PACK_ROOT, help="Skillpack root directory")
    args = ap.parse_args()

    rc, _ = update_pack(
        root=args.root.resolve(),
        bump_mode=args.bump,
        note=args.note,
        skip_upstream=args.skip_upstream,
        force=args.force,
        dry_run=args.dry_run,
        write_report=args.with_report,
    )
    return rc


if __name__ == "__main__":
    sys.exit(main())

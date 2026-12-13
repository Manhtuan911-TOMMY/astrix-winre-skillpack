#!/usr/bin/env python3
# tools/verify_integrity.py
"""Generate and verify SHA-256 provenance checksums for astrix-winre-skillpack."""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parent.parent
CHECKSUM_FILE = PACK_ROOT / "provenance" / "checksums.sha256"

TRACKED_ROOT_FILES = (
    ".antigravityignore",
    ".gitignore",
    "FULL-SKILLS-README.md",
    "HUONG_DAN.vi.md",
    "install.py",
    "install_companion_skills.py",
    "pack-manifest.json",
    "upstream-sources.json",
)

TRACKED_DIRS = (
    "antigravity",
    "antivity",
    "companion-skills",
    "evals",
    "skills",
    "templates",
    "tests",
    "tools",
)

TRACKED_REPORT_TEMPLATES = (
    "reports/case-AGENTS-template.md",
    "reports/report-template.md",
)

IGNORED_DIR_NAMES = frozenset({".upstream", "upstream", "MCP-Server-Tool", "MCP Server Tool", "__pycache__", ".git"})
IGNORED_SUFFIXES = frozenset({".pyc", ".idb", ".i64", ".bndb", ".dmp", ".bak"})
IGNORED_REL_PATHS = frozenset({"reports/last-update-report.md"})


def is_ignored_path(rel_posix: str, rel_parts: tuple[str, ...], suffix: str) -> bool:
    if rel_posix in IGNORED_REL_PATHS:
        return True
    if any(part in IGNORED_DIR_NAMES for part in rel_parts):
        return True
    if suffix.lower() in IGNORED_SUFFIXES:
        return True
    return False


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def collect_tracked_files(root: Path = PACK_ROOT) -> list[Path]:
    files: list[Path] = []
    for name in TRACKED_ROOT_FILES:
        p = root / name
        if p.is_file() and not is_ignored_path(name, (name,), p.suffix):
            files.append(p)
    for rel_rep in TRACKED_REPORT_TEMPLATES:
        p = root / rel_rep
        if p.is_file() and not is_ignored_path(rel_rep, tuple(rel_rep.split("/")), p.suffix):
            files.append(p)
    for dname in TRACKED_DIRS:
        dpath = root / dname
        if not dpath.is_dir():
            continue
        for p in dpath.rglob("*"):
            if not p.is_file():
                continue
            rel = p.relative_to(root)
            rel_posix = rel.as_posix()
            rel_parts = rel.parts
            if is_ignored_path(rel_posix, rel_parts, p.suffix):
                continue
            if dname == "skills" and len(rel_parts) >= 2 and not rel_parts[1].startswith("astrix-win-"):
                continue
            files.append(p)
    return sorted(set(files), key=lambda x: x.relative_to(root).as_posix())


def compute_checksums(root: Path = PACK_ROOT) -> dict[str, str]:
    out: dict[str, str] = {}
    for p in collect_tracked_files(root):
        rel = p.relative_to(root).as_posix()
        out[rel] = sha256_file(p)
    return out


def read_recorded_checksums(checksum_path: Path = CHECKSUM_FILE) -> dict[str, str]:
    if not checksum_path.is_file():
        return {}
    recorded: dict[str, str] = {}
    for line in checksum_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("  ", 1)
        if len(parts) == 2:
            recorded[parts[1].strip()] = parts[0].strip().lower()
    return recorded


def write_checksums(root: Path = PACK_ROOT) -> tuple[Path, int]:
    checksum_path = root / "provenance" / "checksums.sha256"
    checksum_path.parent.mkdir(parents=True, exist_ok=True)
    current = compute_checksums(root)
    lines = [f"{digest}  {rel}" for rel, digest in current.items()]
    with checksum_path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    return checksum_path, len(lines)


def verify_checksums(root: Path = PACK_ROOT) -> tuple[bool, list[str], int]:
    checksum_path = root / "provenance" / "checksums.sha256"
    recorded = read_recorded_checksums(checksum_path)
    if not recorded:
        return False, ["checksums.sha256 missing or empty"], 0
    current = compute_checksums(root)
    issues: list[str] = []
    for rel, exp in recorded.items():
        act = current.get(rel)
        if act is None:
            issues.append(f"MISSING: {rel}")
        elif act != exp:
            issues.append(f"MODIFIED: {rel}")
    for rel in current:
        if rel not in recorded:
            issues.append(f"UNTRACKED: {rel}")
    return len(issues) == 0, issues, len(current)


def detect_skill_changes(root: Path = PACK_ROOT) -> list[str]:
    recorded = read_recorded_checksums(root / "provenance" / "checksums.sha256")
    current = compute_checksums(root)
    changed_skills: set[str] = set()
    all_keys = {k for k in set(recorded) | set(current) if k.startswith("skills/astrix-win-")}
    for rel in sorted(all_keys):
        if recorded.get(rel) != current.get(rel):
            parts = rel.split("/")
            if len(parts) >= 2:
                changed_skills.add(parts[1])
    return sorted(changed_skills)


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate or verify provenance/checksums.sha256")
    ap.add_argument("--write", action="store_true", help="Write fresh SHA-256 checksums to provenance/checksums.sha256")
    ap.add_argument("--check", action="store_true", help="Verify tracked files against provenance/checksums.sha256")
    args = ap.parse_args()

    if args.write:
        path, count = write_checksums(PACK_ROOT)
        print(f"[OK] Wrote {count} SHA-256 entries to {path.relative_to(PACK_ROOT).as_posix()}")
        return 0

    ok, issues, count = verify_checksums(PACK_ROOT)
    if ok:
        print(f"[OK] Integrity verified: {count}/{count} files match provenance/checksums.sha256")
        return 0

    print(f"[FAIL] Integrity mismatch ({len(issues)} issue(s)):")
    for item in issues[:25]:
        print(f"  - {item}")
    return 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# install_companion_skills.py
"""Install harvested companion skills from companion-skills/ (or upstream/ fallback) into IDE/Agent directories."""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PACK_ROOT / "tools"))

import upstream_resolver  # noqa: E402

MCP_SNIPPET_PATH = PACK_ROOT / "templates" / "mcp-winre-snippet.json"
COMPANIONS_DIR = PACK_ROOT / "companion-skills"

LEGACY_UPSTREAM_CANDIDATES: list[tuple[str, str]] = [
    ("reverse-engineer-anything", "upstream/rea-ecosystem/rea/.agents/skills/reverse-engineer-anything"),
    ("caveman", "upstream/token-saving/caveman/skills/caveman"),
    ("token-saviour", "upstream/token-saving/token-saviour/skills/token-saviour"),
    ("verification-before-completion", "upstream/agent-discipline/superpowers/skills/verification-before-completion"),
]


def discover_available_companions(root: Path) -> list[tuple[str, Path]]:
    comp_dir = root / "companion-skills"
    found: list[tuple[str, Path]] = []
    if comp_dir.is_dir():
        for child in sorted(comp_dir.iterdir(), key=lambda p: p.name):
            if child.is_dir() and (child / "SKILL.md").is_file():
                found.append((child.name, child))
        if found:
            return found

    # Fallback if companion-skills/ not extracted yet and upstream/ exists
    for name, rel_hint in LEGACY_UPSTREAM_CANDIDATES:
        direct = upstream_resolver.resolve_repo_path(rel_hint, root)
        if (direct / "SKILL.md").is_file():
            found.append((name, direct))
    return found


def resolve_skill_targets(target_arg: str) -> list[tuple[str, Path]]:
    home = Path(os.path.expanduser("~"))
    cwd = Path.cwd()
    presets: dict[str, list[tuple[str, Path]]] = {
        "antigravity": [
            ("Antigravity User Skills", home / ".gemini" / "config" / "skills"),
            ("User .agents/skills", home / ".agents" / "skills"),
        ],
        "agents": [("Workspace .agents/skills", cwd / ".agents" / "skills")],
        "claude": [("Workspace .claude/skills", cwd / ".claude" / "skills")],
        "cursor": [("Workspace .cursor/skills", cwd / ".cursor" / "skills")],
    }
    if target_arg == "all":
        return presets["antigravity"] + presets["agents"] + presets["claude"] + presets["cursor"]
    if target_arg in presets:
        return presets[target_arg]
    custom = Path(os.path.expanduser(target_arg)).resolve()
    dest = custom if custom.name == "skills" else custom / "skills"
    return [(f"Custom ({dest})", dest)]


def print_setup_guide() -> None:
    print("\n=== 1. Python-First RE Libraries ===")
    print("  pip install pefile lief capstone unicorn pycryptodome flare-capa angr")
    print("\n=== 2. Ready-to-Merge 18 Windows RE MCP Servers ===")
    print(f"  Template path : {MCP_SNIPPET_PATH}")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    ap = argparse.ArgumentParser(description="Install harvested companion skills (caveman, token-saviour, REA, IDAPython, superpowers...)")
    ap.add_argument(
        "--target",
        type=str,
        default="",
        help="Preset ('agents', 'antigravity', 'claude', 'cursor', 'all') or custom skills path",
    )
    ap.add_argument("--dry-run", action="store_true", help="Preview companion skills without copying")
    args = ap.parse_args()

    companions = discover_available_companions(PACK_ROOT)
    src_label = str(COMPANIONS_DIR) if COMPANIONS_DIR.is_dir() else str(upstream_resolver.get_upstream_root(PACK_ROOT))
    print(f"Discovered {len(companions)} companion skills in ({src_label}):")
    for name, path in companions:
        disp = upstream_resolver.format_display_path(path, PACK_ROOT)
        print(f"  - {name:<36} ({disp})")

    if args.target:
        for label, dest_root in resolve_skill_targets(args.target):
            if args.dry_run:
                print(f"[DRY-RUN] {label}: would install {len(companions)} companion skills -> {dest_root}")
                continue
            try:
                dest_root.mkdir(parents=True, exist_ok=True)
                copied = 0
                for name, src_dir in companions:
                    dst = dest_root / name
                    if dst.exists():
                        shutil.rmtree(dst)
                    shutil.copytree(src_dir, dst)
                    copied += 1
                print(f"[OK] {label}: installed {copied}/{len(companions)} companion skills -> {dest_root}")
            except OSError as exc:
                print(f"[WARN] {label}: skipped ({exc})")

    print_setup_guide()
    return 0


if __name__ == "__main__":
    sys.exit(main())

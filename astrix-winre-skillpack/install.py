#!/usr/bin/env python3
# install.py
"""Installer for astrix-winre-skillpack: deploys 32 astrix-win-* skills + Safe-Merge GEMINI.md orchestrator."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parent
BEGIN_MARKER = "<!-- BEGIN:ASTRIX-WINRE -->"
END_MARKER = "<!-- END:ASTRIX-WINRE -->"

BLOCK_PATTERN = re.compile(
    re.escape(BEGIN_MARKER) + r".*?" + re.escape(END_MARKER),
    re.DOTALL,
)


def write_utf8(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)


def wrap_winre_block(gemini_body: str) -> str:
    return f"{BEGIN_MARKER}\n{gemini_body.strip()}\n{END_MARKER}"


def inspect_gemini_mode(gemini_dest: Path) -> str:
    if not gemini_dest.is_file():
        return "CREATE"
    existing = gemini_dest.read_text(encoding="utf-8", errors="replace")
    if BEGIN_MARKER in existing and END_MARKER in existing:
        return "UPDATE-BLOCK"
    return "MERGE"


def safe_merge_gemini(gemini_dest: Path, src_gemini_text: str, dry_run: bool = False) -> str:
    mode = inspect_gemini_mode(gemini_dest)
    block = wrap_winre_block(src_gemini_text)
    bak_path = Path(f"{gemini_dest}.bak")

    if dry_run:
        return mode

    if mode == "CREATE":
        write_utf8(gemini_dest, block + "\n")
        return mode

    existing = gemini_dest.read_text(encoding="utf-8", errors="replace")
    if not bak_path.exists():
        shutil.copy2(gemini_dest, bak_path)

    if mode == "UPDATE-BLOCK":
        updated = BLOCK_PATTERN.sub(lambda _: block, existing, count=1)
        if not updated.endswith("\n"):
            updated += "\n"
        write_utf8(gemini_dest, updated)
        return mode

    # mode == "MERGE": preserve 100% of existing GEMINI.md and append demarcated block
    sep = "\n\n" if existing.strip() else ""
    merged = existing.rstrip() + sep + block + "\n"
    write_utf8(gemini_dest, merged)
    return mode


def safe_unmerge_gemini(gemini_dest: Path, dry_run: bool = False) -> str:
    if not gemini_dest.is_file():
        return "SKIP-MISSING"
    existing = gemini_dest.read_text(encoding="utf-8", errors="replace")
    if BEGIN_MARKER not in existing or END_MARKER not in existing:
        return "SKIP-NO-BLOCK"
    if dry_run:
        return "REMOVE-BLOCK"

    cleaned = BLOCK_PATTERN.sub("", existing)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    if cleaned:
        write_utf8(gemini_dest, cleaned + "\n")
        return "REMOVED-BLOCK"
    gemini_dest.unlink()
    return "REMOVED-EMPTY-FILE"


def resolve_targets(target_arg: str) -> list[tuple[str, Path, Path | None]]:
    home = Path(os.path.expanduser("~"))
    cwd = Path.cwd()
    presets: dict[str, list[tuple[str, Path, Path | None]]] = {
        "antigravity": [
            (
                "Antigravity User Skills",
                home / ".gemini" / "config" / "skills",
                home / ".gemini" / "antigravity" / "GEMINI.md",
            ),
            ("User .agents/skills", home / ".agents" / "skills", None),
        ],
        "agents": [("Workspace .agents/skills", cwd / ".agents" / "skills", cwd / ".agents" / "GEMINI.md")],
        "claude": [("Workspace .claude/skills", cwd / ".claude" / "skills", cwd / ".claude" / "GEMINI.md")],
        "cursor": [("Workspace .cursor/skills", cwd / ".cursor" / "skills", cwd / ".cursor" / "GEMINI.md")],
    }
    if target_arg == "all":
        return presets["antigravity"] + presets["agents"] + presets["claude"] + presets["cursor"]
    if target_arg in presets:
        return presets[target_arg]

    custom = Path(target_arg).expanduser().resolve()
    if custom.name == "skills":
        skills_dest = custom
        gemini_dest = custom.parent / "GEMINI.md"
    else:
        skills_dest = custom / "skills"
        gemini_dest = custom / "GEMINI.md"
    return [(f"Custom ({custom})", skills_dest, gemini_dest)]


def check_target(label: str, skills_dest: Path, gemini_dest: Path | None, expected_count: int, expected_ver: str) -> bool:
    if not skills_dest.is_dir():
        print(f"  [MISSING] {label}: {skills_dest} does not exist")
        return False
    installed = [
        d
        for d in skills_dest.iterdir()
        if d.is_dir() and d.name.startswith("astrix-win-") and (d / "SKILL.md").is_file()
    ]
    has_block = True
    if gemini_dest is not None:
        has_block = gemini_dest.is_file() and BEGIN_MARKER in gemini_dest.read_text(encoding="utf-8", errors="ignore")
    ok = len(installed) >= expected_count and has_block
    tag = "[OK]" if ok else "[WARN]"
    g_state = "block=OK" if has_block else "block=MISSING"
    print(f"  {tag} {label}: {len(installed)}/{expected_count} astrix-win-* skills | {g_state} (target v{expected_ver})")
    return ok


def uninstall_target(label: str, skills_dest: Path, gemini_dest: Path | None, dry_run: bool = False) -> None:
    removed_skills = 0
    if skills_dest.is_dir():
        for child in sorted(skills_dest.iterdir()):
            if child.is_dir() and child.name.startswith("astrix-win-"):
                removed_skills += 1
                if not dry_run:
                    shutil.rmtree(child)

    g_action = "NONE"
    if gemini_dest is not None:
        g_action = safe_unmerge_gemini(gemini_dest, dry_run=dry_run)
        cfg_file = gemini_dest.parent / "astrix-winre-config.json"
        if not dry_run and cfg_file.is_file():
            cfg_file.unlink()

    prefix = "[DRY-RUN]" if dry_run else "[OK]"
    print(f"{prefix} Uninstall {label}: removed_skills={removed_skills} | GEMINI.md={g_action} ({gemini_dest})")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    ap = argparse.ArgumentParser(description="Install or Safe-Merge astrix-winre-skillpack into IDE / Agent directories")
    ap.add_argument(
        "--target",
        type=str,
        default="agents",
        help="Preset ('antigravity', 'agents', 'claude', 'cursor', 'all') or custom target directory",
    )
    ap.add_argument("--dry-run", action="store_true", help="Preview CREATE / MERGE / UPDATE-BLOCK actions without writing")
    ap.add_argument("--check", action="store_true", help="Verify installed skill count and ASTRIX-WINRE block")
    ap.add_argument("--uninstall", action="store_true", help="Remove astrix-win-* skills and strip ASTRIX-WINRE block safely")
    args = ap.parse_args()

    manifest = json.loads((PACK_ROOT / "pack-manifest.json").read_text(encoding="utf-8"))
    ver = manifest["version"]
    skills = manifest["skills"]
    src_skills_dir = PACK_ROOT / "skills"
    src_gemini_text = (PACK_ROOT / "antigravity" / "GEMINI.md").read_text(encoding="utf-8")
    src_config = PACK_ROOT / "antigravity" / "config.json"

    targets = resolve_targets(args.target)

    if args.check:
        all_ok = True
        for label, skills_dest, gemini_dest in targets:
            if not check_target(label, skills_dest, gemini_dest, len(skills), ver):
                all_ok = False
        return 0 if all_ok else 1

    if args.uninstall:
        for label, skills_dest, gemini_dest in targets:
            uninstall_target(label, skills_dest, gemini_dest, dry_run=args.dry_run)
        return 0

    for label, skills_dest, gemini_dest in targets:
        if args.dry_run:
            print(f"[DRY-RUN] {label}: skills -> COPY {len(skills)} astrix-win-* folders into {skills_dest}")
            if gemini_dest:
                mode = safe_merge_gemini(gemini_dest, src_gemini_text, dry_run=True)
                bak_note = f" (backup -> {gemini_dest}.bak)" if mode in ("MERGE", "UPDATE-BLOCK") and not Path(f"{gemini_dest}.bak").exists() else ""
                print(f"[DRY-RUN] {label}: GEMINI.md -> [{mode}] {gemini_dest}{bak_note}")
            continue

        skills_dest.mkdir(parents=True, exist_ok=True)
        copied = 0
        for s in skills:
            sname = s["name"]
            s_src = src_skills_dir / sname
            s_dst = skills_dest / sname
            if s_dst.exists():
                shutil.rmtree(s_dst)
            shutil.copytree(s_src, s_dst)
            copied += 1

        print(f"[OK] {label}: installed {copied}/{len(skills)} skills (v{ver}) -> {skills_dest}")
        if gemini_dest:
            mode = safe_merge_gemini(gemini_dest, src_gemini_text, dry_run=False)
            shutil.copy2(src_config, gemini_dest.parent / "astrix-winre-config.json")
            print(f"[OK] {label}: GEMINI.md [{mode}] -> {gemini_dest}")

    return 0


if __name__ == "__main__":
    sys.exit(main())

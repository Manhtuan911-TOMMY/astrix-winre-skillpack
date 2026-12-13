#!/usr/bin/env python3
# tools/prune_upstream.py
"""Extract essential companion skills & IDA MCP runtimes out of upstream/, then delete upstream/ to save ~640 MB."""

from __future__ import annotations

import argparse
import os
import shutil
import stat
import sys
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACK_ROOT / "tools"))

import upstream_resolver  # noqa: E402

ESSENTIAL_COMPANION_SKILLS: list[tuple[str, str, bool]] = [
    # (dest_skill_name, upstream_relative_path, single_skill_md_only)
    ("caveman", "upstream/token-saving/caveman/skills/caveman", False),
    ("caveman-compress", "upstream/token-saving/caveman/skills/caveman-compress", False),
    ("token-saviour", "upstream/token-saving/token-saviour/skills/token-saviour", False),
    ("ponytail", "upstream/token-saving/ponytail/skills/ponytail", False),
    ("headroom", "upstream/token-saving/headroom/skills/headroom", False),
    ("verification-before-completion", "upstream/agent-discipline/superpowers/skills/verification-before-completion", False),
    ("systematic-debugging", "upstream/agent-discipline/superpowers/skills/systematic-debugging", False),
    ("reverse-engineer-anything", "upstream/rea-ecosystem/rea/.agents/skills/reverse-engineer-anything", False),
    ("idapython", "upstream/mcp-servers/ida-pro-mcp/skills/idapython", False),
    ("x64dbg-mcp", "upstream/mcp-servers/x64dbg-mcp-server", True),
    ("reversecore-mcp", "upstream/python-re/Reversecore_MCP/.agents/skills/reversecore-mcp", False),
    ("headless-ghidra", "upstream/python-re/headless-ghidra/headless-ghidra", False),
    ("yara-rule-authoring", "upstream/skills-packs/trailofbits-skills/plugins/yara-authoring/skills/yara-rule-authoring", False),
    ("malware-analysis-static", "upstream/skills-packs/malware-analysis-static", True),
    ("claude-reverse-engineering", "upstream/skills-packs/claude-reverse-engineering-skill/skills/reverse-engineering", False),
    ("reap-native-binary-exploration", "upstream/rea-ecosystem/REA-Prompts/Skills/reap-03-native-binary-exploration", False),
    ("reap-malware-analysis", "upstream/rea-ecosystem/REA-Prompts/Skills/reap-17-malware-analysis", False),
    ("reap-deobfuscation", "upstream/rea-ecosystem/REA-Prompts/Skills/reap-18-advanced-binary-exploration-and-deobfuscation", False),
    ("reap-kernel-driver-research", "upstream/rea-ecosystem/REA-Prompts/Skills/reap-19-kernel-and-driver-exploitation-research", False),
    ("reap-protector-obfuscator", "upstream/rea-ecosystem/REA-Prompts/Skills/reap-21-protector-and-obfuscator-research", False),
    ("reap-go-rust-recovery", "upstream/rea-ecosystem/REA-Prompts/Skills/reap-22-go-and-rust-binary-source-recovery", False),
]

ESSENTIAL_IDA_MCPS: list[tuple[str, str]] = [
    ("ida-mcp", "upstream/mcp-servers/ida-mcp"),
    ("ida-pro-mcp", "upstream/mcp-servers/ida-pro-mcp"),
]


def _force_remove_readonly(func, path, _exc_info) -> None:
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except OSError:
        pass


def rmtree_windows_safe(target: Path) -> None:
    if not target.exists():
        return
    if sys.version_info >= (3, 12):
        shutil.rmtree(target, onexc=_force_remove_readonly)
    else:
        shutil.rmtree(target, onerror=_force_remove_readonly)


def dir_size_mb(target: Path) -> float:
    if not target.is_dir():
        return 0.0
    total = 0
    for dp, _, fns in os.walk(target):
        for fn in fns:
            try:
                total += os.path.getsize(os.path.join(dp, fn))
            except OSError:
                pass
    return round(total / (1024 * 1024), 2)


def harvest_and_prune(pack_root: Path = PACK_ROOT, delete_upstream: bool = True) -> int:
    up_root = upstream_resolver.get_upstream_root(pack_root)
    tools_root = upstream_resolver.get_tools_root(pack_root)
    companions_dir = pack_root / "companion-skills"
    companions_dir.mkdir(parents=True, exist_ok=True)

    before_mb = dir_size_mb(up_root)
    print(f"=== TRÍCH XUẤT TINH HOA TỪ UPSTREAM ({before_mb} MB) ===")

    ignore_heavy = shutil.ignore_patterns(
        ".git", "__pycache__", "*.pyc", "node_modules", ".venv", "tests", "images", "*.png", "*.jpg", "*.gif", "*.mp4", "*.zip"
    )

    # 1. Harvest IDA MCP runtimes into MCP-Server-Tool/servers/python/ so IDA 9.4 MCP works without upstream/
    py_servers = tools_root / "servers" / "python"
    py_servers.mkdir(parents=True, exist_ok=True)
    for mcp_name, rel_path in ESSENTIAL_IDA_MCPS:
        src = upstream_resolver.resolve_repo_path(rel_path, pack_root)
        dst = py_servers / mcp_name
        if src.is_dir():
            shutil.copytree(src, dst, ignore=ignore_heavy, dirs_exist_ok=True)
            print(f"  [OK] Đã chuyển runtime {mcp_name} -> {dst}")

    # 2. Harvest 21 essential companion skills into companion-skills/
    harvested = 0
    for skill_name, rel_path, single_only in ESSENTIAL_COMPANION_SKILLS:
        src = upstream_resolver.resolve_repo_path(rel_path, pack_root)
        dst = companions_dir / skill_name
        if not (src / "SKILL.md").is_file():
            continue
        dst.mkdir(parents=True, exist_ok=True)
        if single_only:
            shutil.copy2(src / "SKILL.md", dst / "SKILL.md")
            for sub in ("references", "scripts", "playbooks"):
                if (src / sub).is_dir():
                    shutil.copytree(src / sub, dst / sub, ignore=ignore_heavy, dirs_exist_ok=True)
        else:
            shutil.copytree(src, dst, ignore=ignore_heavy, dirs_exist_ok=True)
        harvested += 1

    comp_mb = dir_size_mb(companions_dir)
    print(f"  [OK] Đã trích xuất {harvested} companion skills quan trọng -> {companions_dir} (chỉ {comp_mb} MB!)")

    # 3. Delete heavy upstream/ folder if requested
    if delete_upstream and up_root.is_dir():
        print(f"  [ĐANG XÓA] Đang dọn sạch thư mục nặng {up_root} ({before_mb} MB)...")
        rmtree_windows_safe(up_root)
        if not up_root.exists():
            print(f"  [THÀNH CÔNG] Đã xóa hoàn toàn {up_root} — giải phóng {before_mb} MB dung lượng!")
        else:
            print(f"  [WARN] Một vài tệp trong {up_root} đang mở, còn lại {dir_size_mb(up_root)} MB.")

    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Harvest essential skills/MCPs from upstream/ and delete upstream/")
    ap.add_argument("--keep-upstream", action="store_true", help="Only extract essentials without deleting upstream/")
    args = ap.parse_args()
    return harvest_and_prune(PACK_ROOT, delete_upstream=not args.keep_upstream)


if __name__ == "__main__":
    sys.exit(main())

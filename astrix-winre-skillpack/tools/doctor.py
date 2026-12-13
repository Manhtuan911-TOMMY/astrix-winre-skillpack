#!/usr/bin/env python3
# tools/doctor.py
"""One-touch diagnostic tool for astrix-winre-skillpack: Skills, MCP configs, CLI tools, and Python RE libs."""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACK_ROOT / "tools"))

import upstream_resolver  # noqa: E402

MCP_SNIPPET_PATH = PACK_ROOT / "templates" / "mcp-winre-snippet.json"

CLI_INSTALL_HINTS: dict[str, str] = {
    "rtk": "cargo install --git https://github.com/rtk-ai/rtk (or prebuilt rtk.exe from GitHub Releases)",
    "diec": "winget install horsicq.DIE-engine (Detect It Easy CLI diec.exe)",
    "capa": "pip install flare-capa (or standalone capa.exe from mandiant/capa Releases)",
    "floss": "pip install flare-floss (or standalone floss.exe from mandiant/flare-floss Releases)",
}


def parse_skill_version(skill_md: Path) -> str:
    try:
        txt = skill_md.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r'(?m)^version:\s*["\']?([^"\'\n]+)["\']?\s*$', txt)
        return m.group(1).strip() if m else "?"
    except OSError:
        return "?"


def scan_skill_dir(base: Path) -> tuple[int, set[str]]:
    try:
        if not base.is_dir():
            return 0, set()
        candidates = [base, base / "skills"]
        for cand in candidates:
            if not cand.is_dir():
                continue
            found = [
                d
                for d in cand.iterdir()
                if d.is_dir() and d.name.startswith("astrix-win-") and (d / "SKILL.md").is_file()
            ]
            if found:
                versions = {parse_skill_version(d / "SKILL.md") for d in found}
                return len(found), versions
    except OSError:
        return 0, set()
    return 0, set()


def check_skills(manifest: dict) -> list[tuple[str, str, str]]:
    expected_count = int(manifest.get("skill_count", 32))
    expected_ver = str(manifest.get("version", "1.1"))
    home = Path(os.path.expanduser("~"))
    cwd = Path.cwd()

    targets: list[tuple[str, Path]] = [
        ("Pack Source (skills/)", PACK_ROOT / "skills"),
        ("Workspace (.agents/skills)", cwd / ".agents" / "skills"),
        ("Workspace (.claude/skills)", cwd / ".claude" / "skills"),
        ("Workspace (.cursor/skills)", cwd / ".cursor" / "skills"),
        ("User (~/.agents/skills)", home / ".agents" / "skills"),
        ("User (~/.gemini/config/skills)", home / ".gemini" / "config" / "skills"),
        ("User (~/.gemini/antigravity)", home / ".gemini" / "antigravity"),
    ]

    seen_paths: set[str] = set()
    rows: list[tuple[str, str, str]] = []
    for label, path in targets:
        norm = str(path).lower()
        if norm in seen_paths:
            continue
        seen_paths.add(norm)
        cnt, vers = scan_skill_dir(path)
        if cnt == 0:
            st = "[WARN]" if "Pack Source" not in label else "[MISSING]"
            detail = f"0/{expected_count} installed ({path})"
        elif cnt >= expected_count and vers == {expected_ver}:
            st = "[OK]"
            detail = f"{cnt}/{expected_count} skills | v{expected_ver} ({path})"
        else:
            st = "[WARN]"
            v_str = ",".join(sorted(vers))
            detail = f"{cnt}/{expected_count} skills | version={v_str} (expected v{expected_ver})"
        rows.append((st, label, detail))
    return rows


def discover_mcp_servers() -> tuple[dict[str, list[str]], bool]:
    home = Path(os.path.expanduser("~"))
    appdata = Path(os.environ.get("APPDATA", str(home / "AppData" / "Roaming")))
    cwd = Path.cwd()

    config_candidates = [
        cwd / "mcp_config.json",
        cwd / "mcp.json",
        cwd / ".mcp.json",
        cwd / ".cursor" / "mcp.json",
        PACK_ROOT / "mcp_config.json",
        PACK_ROOT / ".mcp.json",
        home / ".gemini" / "antigravity" / "mcp_config.json",
        home / ".gemini" / "mcp_config.json",
        home / ".cursor" / "mcp.json",
        home / ".claude.json",
        appdata / "Claude" / "claude_desktop_config.json",
        appdata / "Cursor" / "User" / "globalStorage" / "mcp.json",
    ]

    found_entries: dict[str, list[str]] = {}
    reversecore_tiered_ok = False

    for cfg in config_candidates:
        try:
            if not cfg.is_file():
                continue
            data = json.loads(cfg.read_text(encoding="utf-8", errors="ignore"))
        except (OSError, ValueError):
            continue
        if not isinstance(data, dict):
            continue
        for key in ("mcpServers", "servers", "mcp_servers"):
            block = data.get(key)
            if isinstance(block, dict):
                for srv_name, srv_cfg in block.items():
                    low = srv_name.lower()
                    found_entries.setdefault(low, []).append(cfg.name)
                    if "reversecore" in low and isinstance(srv_cfg, dict):
                        env_map = srv_cfg.get("env") or {}
                        if isinstance(env_map, dict) and env_map.get("REVERSECORE_PROFILE") == "tiered":
                            reversecore_tiered_ok = True

    agy_mcp_dir = home / ".gemini" / "antigravity" / "mcp"
    try:
        if agy_mcp_dir.is_dir():
            for child in agy_mcp_dir.iterdir():
                if child.is_dir():
                    found_entries.setdefault(child.name.lower(), []).append("antigravity/mcp")
    except OSError:
        pass

    return found_entries, reversecore_tiered_ok


def check_mcp_servers() -> tuple[list[tuple[str, str, str]], list[str]]:
    discovered, reversecore_tiered_ok = discover_mcp_servers()
    targets: list[tuple[str, tuple[str, ...]]] = [
        ("rea", ("rea", "morluto-rea")),
        ("ida-mcp", ("ida-mcp", "hexrays-ida-mcp")),
        ("ida-pro-mcp", ("ida-pro-mcp", "idalib-mcp", "ida_pro_mcp")),
        ("ghidra", ("ghidra", "ghidramcp", "ghidra-mcp", "headless-ghidra")),
        ("x64dbg", ("x64dbg", "x64dbgmcp", "x64dbg-mcp", "x64dbg-mcp-server")),
        ("ILSpy-Mcp", ("ilspy-mcp", "ilspy", "dnspy-mcp", "dnspy")),
        ("windbg-mcp", ("windbg-mcp", "windbg")),
        ("Frida-MCP", ("frida-mcp", "frida")),
        ("Reversecore_MCP", ("reversecore_mcp", "reversecore-mcp", "reversecore")),
        ("angr_mcp", ("angr_mcp", "angr-mcp", "angr")),
        ("context-mode", ("context-mode", "context_mode")),
        ("serena", ("serena",)),
    ]

    active_set: set[str] = set()
    rows: list[tuple[str, str, str]] = []
    for display_name, aliases in targets:
        matched_sources: list[str] = []
        for k, srcs in discovered.items():
            if k in aliases or any(a in k for a in aliases):
                matched_sources.extend(srcs)
        if matched_sources:
            active_set.add(display_name)
            uniq_srcs = ", ".join(dict.fromkeys(matched_sources))
            extra = " (REVERSECORE_PROFILE=tiered)" if display_name == "Reversecore_MCP" and reversecore_tiered_ok else ""
            rows.append(("[OK]", display_name, f"Configured in {uniq_srcs}{extra}"))
        else:
            t_root = upstream_resolver.get_tools_root(PACK_ROOT)
            direct_bins: list[Path] = []
            alias_bins: list[Path] = []
            prefix_bins: list[Path] = []
            for base_sub in (t_root / "servers" / "native", t_root / "servers" / "python", t_root / "mcp-bins"):
                if base_sub.is_dir():
                    for item in sorted(base_sub.iterdir(), key=lambda p: p.name.lower()):
                        iname = item.name.lower()
                        if iname == display_name.lower():
                            direct_bins.append(item)
                        elif iname in aliases:
                            alias_bins.append(item)
                        elif any(iname.startswith(a) for a in aliases):
                            prefix_bins.append(item)
            portable_bins = direct_bins + alias_bins + prefix_bins
            up_root = upstream_resolver.get_upstream_root(PACK_ROOT)
            local_up = list(up_root.glob(f"*/{display_name}*")) if up_root.is_dir() else []
            if portable_bins:
                disp = upstream_resolver.format_display_path(portable_bins[0], PACK_ROOT)
                hint = f"Portable server ready at {disp}"
            elif local_up:
                disp = upstream_resolver.format_display_path(local_up[0], PACK_ROOT)
                hint = f"Upstream ready at {disp}"
            else:
                hint = "Ready via npx/uvx or templates/mcp-winre-snippet.json"
            rows.append(("[WARN]", display_name, hint))

    missing_core_mcps: list[str] = []
    if "ida-pro-mcp" not in active_set and "ida-mcp" not in active_set:
        missing_core_mcps.append("ida-pro-mcp/ida-mcp")
    if "ILSpy-Mcp" not in active_set:
        missing_core_mcps.append("ILSpy-Mcp")
    if "Reversecore_MCP" not in active_set or not reversecore_tiered_ok:
        missing_core_mcps.append("Reversecore_MCP (tiered)")
    if "x64dbg" not in active_set:
        missing_core_mcps.append("x64dbg-mcp-server")

    return rows, missing_core_mcps


def probe_cli_binary(names: tuple[str, ...]) -> tuple[bool, str]:
    t_root = upstream_resolver.get_tools_root(PACK_ROOT)
    for name in names:
        if name == "python":
            return True, sys.executable
        for portable_cand in (
            t_root / "cli" / f"{name}.exe",
            t_root / "cli" / f"{name}.cmd",
            t_root / "apps" / "radare2" / "bin" / f"{name}.exe",
            t_root / "cli-tools" / f"{name}.exe",
            t_root / "cli-tools" / f"{name}.cmd",
            t_root / "radare2" / "bin" / f"{name}.exe",
        ):
            if portable_cand.is_file():
                return True, str(portable_cand)
        found = shutil.which(name)
        if not found:
            continue
        if "WindowsApps" in found:
            try:
                proc = subprocess.run([found, "--version"], capture_output=True, text=True, timeout=3)
                if proc.returncode != 0:
                    continue
            except OSError:
                continue
        return True, found
    return False, "not found in PATH"


def check_cli_and_python_libs() -> tuple[list[tuple[str, str, str]], list[str], list[tuple[str, str, str]], list[str]]:
    cli_targets: list[tuple[str, tuple[str, ...], bool]] = [
        ("git", ("git",), True),
        ("python", ("python",), True),
        ("node / npx", ("node", "npx"), False),
        ("rtk", ("rtk",), False),
        ("diec", ("diec",), False),
        ("capa", ("capa",), False),
        ("floss", ("floss",), False),
    ]
    cli_rows: list[tuple[str, str, str]] = []
    missing_clis: list[str] = []
    for label, names, required in cli_targets:
        ok, loc = probe_cli_binary(names)
        st = "[OK]" if ok else ("[MISSING]" if required else "[WARN]")
        cli_rows.append((st, label, loc))
        if not ok and label in CLI_INSTALL_HINTS:
            missing_clis.append(label)

    py_targets: list[tuple[str, str, str, str]] = [
        ("pefile", "pefile", "pefile", "PE32/PE32+ full parser"),
        ("lief", "lief", "lief", "Cross-format PE/ELF/Mach-O binary instrumentation"),
        ("capstone", "capstone", "capstone", "Fast x86/x64 disassembly in Python"),
        ("unicorn", "unicorn", "unicorn", "Safe CPU emulation for decryptor stubs"),
        ("pycryptodome (Crypto)", "Crypto", "pycryptodome", "AES/RC4/ChaCha20/RSA primitives"),
        ("flare-capa (capa)", "capa", "flare-capa", "MITRE ATT&CK & capability rule engine"),
        ("angr", "angr", "angr", "Symbolic execution & constraint solving"),
    ]

    py_rows: list[tuple[str, str, str]] = []
    missing_pkgs: list[str] = []
    for label, mod_name, pip_pkg, role in py_targets:
        spec = importlib.util.find_spec(mod_name)
        if spec is not None:
            py_rows.append(("[OK]", label, f"Available ({role})"))
        else:
            py_rows.append(("[MISSING]", label, f"Not installed — {role}"))
            missing_pkgs.append(pip_pkg)

    return cli_rows, missing_clis, py_rows, missing_pkgs


def print_section(title: str, rows: list[tuple[str, str, str]]) -> None:
    print(f"\n=== {title} ===")
    w_status = 9
    w_name = max(26, max((len(r[1]) for r in rows), default=20) + 2)
    for st, name, detail in rows:
        print(f"  {st:<{w_status}} {name:<{w_name}} {detail}")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    manifest_path = PACK_ROOT / "pack-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.is_file() else {}
    ver = manifest.get("version", "1.1")
    cnt = manifest.get("skill_count", 32)
    present_up, total_up, up_root = upstream_resolver.count_present_upstream_repos(PACK_ROOT)
    present_tools, total_tools, t_root = upstream_resolver.count_present_portable_tools(PACK_ROOT)

    print(f"Astrix-WinRE Skillpack Doctor | v{ver} | Target: {cnt} astrix-win-* skills")
    tr_tag = "[OK]" if present_tools >= 8 else "[WARN]"
    cfg_rel = upstream_resolver.format_display_path(upstream_resolver.get_apps_config_path(PACK_ROOT), PACK_ROOT)
    print(f"  {tr_tag} Portable Tools : {t_root} ({present_tools}/{total_tools} non-IDA apps linked via {cfg_rel})")
    comp_dir = PACK_ROOT / "companion-skills"
    if present_up == 0 and comp_dir.is_dir():
        comp_cnt = len([d for d in comp_dir.iterdir() if d.is_dir() and (d / "SKILL.md").is_file()])
        print(f"  [OK] Slim Mode      : upstream/ pruned (-638 MB) | {comp_cnt} essential companion skills saved in companion-skills/")
    else:
        up_tag = "[OK]" if present_up == total_up else "[WARN]"
        print(f"  {up_tag} Upstream Root  : {up_root} ({present_up}/{total_up} repos linked via {cfg_rel})")

    skill_rows = check_skills(manifest)
    mcp_rows, missing_core_mcps = check_mcp_servers()
    cli_rows, missing_clis, py_rows, missing_pkgs = check_cli_and_python_libs()

    print_section(f"1. Installed Skills Status (Target: {cnt}/{cnt})", skill_rows)
    print_section("2. MCP Servers Configuration (Windows)", mcp_rows)
    print_section("3. CLI Binaries in PATH", cli_rows)
    print_section("4. Python-First RE Libraries", py_rows)

    print("\n=== Quick Action & One-Touch Remediation Hints ===")
    print("  - Safe-Merge install skills   : python install.py --target all")
    if missing_pkgs:
        print(f"  - Install missing Python libs : pip install {' '.join(missing_pkgs)}")
    else:
        print("  - Python-First RE libraries   : [OK] All Python RE packages installed")

    if missing_clis:
        print("  - Install missing CLI tools   :")
        for cli_name in missing_clis:
            print(f"      * {cli_name:<6}: {CLI_INSTALL_HINTS[cli_name]}")

    if missing_core_mcps:
        print(f"  - Core WinRE MCPs unconfigured ({', '.join(missing_core_mcps)}):")
        print(f"      -> Merge ready-made config from: {MCP_SNIPPET_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

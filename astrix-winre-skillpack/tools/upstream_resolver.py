#!/usr/bin/env python3
# tools/upstream_resolver.py
"""Centralized directory resolver supporting relocated upstream (D:\\upstream) and portable MCP-Server-Tool (apps/cli/servers)."""

from __future__ import annotations

import json
import os
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parent.parent
KNOWN_UPSTREAM_GROUPS = (
    "rea-ecosystem",
    "skills-packs",
    "mcp-servers",
    "token-saving",
    "agent-discipline",
    "dotnet-malware",
    "win-debug-engines",
    "python-re",
)
KNOWN_TOOL_SUBDIRS = (
    "apps",
    "cli",
    "servers",
    "ghidra",
    "x64dbg",
    "dnSpy",
    "ILSpy",
    "radare2",
    "mcp-bins",
    "cli-tools",
)


def get_apps_config_path(pack_root: Path = PACK_ROOT) -> Path:
    """Resolve canonical templates/mcp_apps_paths.json with fallback to legacy root mcp_apps_paths.json."""
    preferred = pack_root / "templates" / "mcp_apps_paths.json"
    if preferred.is_file():
        return preferred
    legacy = pack_root / "mcp_apps_paths.json"
    if legacy.is_file():
        return legacy
    return preferred


def _read_apps_cfg(pack_root: Path = PACK_ROOT) -> dict:
    cfg_path = get_apps_config_path(pack_root)
    if cfg_path.is_file():
        try:
            return json.loads(cfg_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    return {}


def get_configured_upstream_raw(pack_root: Path = PACK_ROOT) -> str:
    env_override = os.environ.get("ASTRIX_UPSTREAM_ROOT", "").strip()
    if env_override:
        return env_override
    val = str(_read_apps_cfg(pack_root).get("upstream_root", "")).strip()
    return val or "upstream"


def get_configured_tools_raw(pack_root: Path = PACK_ROOT) -> str:
    env_override = os.environ.get("ASTRIX_TOOLS_ROOT", "").strip()
    if env_override:
        return env_override
    val = str(_read_apps_cfg(pack_root).get("tools_root", "")).strip()
    return val or "MCP-Server-Tool"


def get_upstream_root(pack_root: Path = PACK_ROOT) -> Path:
    raw = get_configured_upstream_raw(pack_root)
    candidate = Path(os.path.expandvars(os.path.expanduser(raw)))
    if not candidate.is_absolute():
        candidate = (pack_root / candidate).resolve()

    if candidate.is_dir():
        has_direct_group = any((candidate / g).is_dir() for g in KNOWN_UPSTREAM_GROUPS)
        nested = candidate / "upstream"
        if not has_direct_group and nested.is_dir() and any((nested / g).is_dir() for g in KNOWN_UPSTREAM_GROUPS):
            return nested
    return candidate


def get_tools_root(pack_root: Path = PACK_ROOT) -> Path:
    raw = get_configured_tools_raw(pack_root)
    candidate = Path(os.path.expandvars(os.path.expanduser(raw)))
    if not candidate.is_absolute():
        candidate = (pack_root / candidate).resolve()

    if candidate.is_dir():
        has_direct = any((candidate / sub).is_dir() for sub in KNOWN_TOOL_SUBDIRS)
        if not has_direct:
            for folder_name in ("MCP-Server-Tool", "MCP Server Tool"):
                nested = candidate / folder_name
                if nested.is_dir() and any((nested / sub).is_dir() for sub in KNOWN_TOOL_SUBDIRS):
                    return nested
    elif not candidate.exists():
        alt_name = "MCP Server Tool" if candidate.name == "MCP-Server-Tool" else (
            "MCP-Server-Tool" if candidate.name == "MCP Server Tool" else ""
        )
        if alt_name and (candidate.parent / alt_name).is_dir():
            return candidate.parent / alt_name
    return candidate


def expand_path_tokens(raw_path: str, pack_root: Path = PACK_ROOT) -> str:
    if not raw_path:
        return ""
    out = raw_path
    if "<tools_root>" in out:
        out = out.replace("<tools_root>", str(get_tools_root(pack_root)))
    if "<upstream_root>" in out:
        out = out.replace("<upstream_root>", str(get_upstream_root(pack_root)))
    out = os.path.expandvars(os.path.expanduser(out))
    if any(sep in out for sep in ("/", "\\")):
        return str(Path(out))
    return out


def resolve_repo_path(local_path_str: str, pack_root: Path = PACK_ROOT) -> Path:
    norm = local_path_str.replace("\\", "/").strip("/")
    if norm == "upstream":
        return get_upstream_root(pack_root)
    if norm.startswith("upstream/"):
        norm = norm[len("upstream/") :]
    return get_upstream_root(pack_root) / Path(norm)


def resolve_tool_subpath(rel_sub: str, pack_root: Path = PACK_ROOT) -> Path:
    norm = rel_sub.replace("\\", "/").strip("/")
    for prefix in ("MCP-Server-Tool/", "MCP Server Tool/", "<tools_root>/"):
        if norm.startswith(prefix):
            norm = norm[len(prefix) :]
    return get_tools_root(pack_root) / Path(norm)


def count_present_upstream_repos(pack_root: Path = PACK_ROOT) -> tuple[int, int, Path]:
    up_root = get_upstream_root(pack_root)
    up_manifest = pack_root / "upstream-sources.json"
    if not up_manifest.is_file():
        return 0, 36, up_root
    try:
        repos = json.loads(up_manifest.read_text(encoding="utf-8")).get("repositories", [])
    except (OSError, ValueError):
        return 0, 36, up_root

    present = sum(1 for r in repos if resolve_repo_path(r["local_path"], pack_root).is_dir())
    return present, len(repos), up_root


def count_present_portable_tools(pack_root: Path = PACK_ROOT) -> tuple[int, int, Path]:
    t_root = get_tools_root(pack_root)
    cfg = _read_apps_cfg(pack_root).get("apps", {})
    non_ida = [k for k in cfg if k != "ida_pro"]
    present = 0
    for k in non_ida:
        exe_raw = cfg[k].get("exe_path", "")
        inst_raw = cfg[k].get("installer_path", "")
        exp_exe = expand_path_tokens(exe_raw, pack_root)
        exp_inst = expand_path_tokens(inst_raw, pack_root)
        if (exp_exe and Path(exp_exe).is_file()) or (exp_inst and Path(exp_inst).is_file()):
            present += 1
    return present, len(non_ida), t_root


def format_display_path(target: Path, pack_root: Path = PACK_ROOT) -> str:
    try:
        return target.resolve().relative_to(pack_root.resolve()).as_posix()
    except (OSError, ValueError):
        return str(target)

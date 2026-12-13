#!/usr/bin/env python3
# tools/connect_mcp_apps.py
"""Real desktop RE App -> AI MCP connector supporting portable MCP-Server-Tool (e.g. D:\\MCP-Server-Tool) and relocated upstream (D:\\upstream)."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACK_ROOT / "tools"))

import upstream_resolver  # noqa: E402

APPS_CONFIG_PATH = upstream_resolver.get_apps_config_path(PACK_ROOT)
SNIPPET_OUT_PATH = PACK_ROOT / "templates" / "mcp-winre-snippet.json"

APP_ALIASES: dict[str, str] = {
    "ida": "ida_pro",
    "idapro": "ida_pro",
    "ida_pro": "ida_pro",
    "ghidra": "ghidra",
    "x64dbg": "x64dbg",
    "x32dbg": "x64dbg",
    "binja": "binary_ninja",
    "binaryninja": "binary_ninja",
    "binary_ninja": "binary_ninja",
    "dnspy": "dnspy",
    "ilspy": "ilspy",
    "windbg": "windbg",
    "r2": "radare2",
    "radare2": "radare2",
    "frida": "frida",
    "angr": "angr",
    "reversecore": "reversecore",
    "rea": "rea",
}


def write_utf8(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)


def resolve_tool(name: str, fallback: str = "", pack_root: Path = PACK_ROOT) -> str:
    if name == "python":
        return sys.executable
    t_root = upstream_resolver.get_tools_root(pack_root)
    portable_candidates = [
        t_root / "cli" / f"{name}.exe",
        t_root / "cli" / f"{name}.cmd",
        t_root / "apps" / "radare2" / "bin" / f"{name}.exe",
        t_root / "cli-tools" / f"{name}.exe",
        t_root / "cli-tools" / f"{name}.cmd",
        t_root / "radare2" / "bin" / f"{name}.exe",
    ]
    for pc in portable_candidates:
        if pc.is_file():
            return str(pc)

    found = shutil.which(name)
    if found and "WindowsApps" not in found:
        return found
    home = Path(os.path.expanduser("~"))
    common = {
        "uv": home / ".local" / "bin" / "uv.exe",
        "uvx": home / ".local" / "bin" / "uvx.exe",
        "dotnet": Path(r"C:\Program Files\dotnet\dotnet.exe"),
        "npx": Path(r"C:\Program Files\nodejs\npx.cmd"),
    }
    if name in common and common[name].is_file():
        return str(common[name])
    return fallback or name


def check_exe_exists(exe_str: str, pack_root: Path = PACK_ROOT) -> tuple[bool, str]:
    if not exe_str:
        return False, "Chưa khai báo đường dẫn"
    expanded = upstream_resolver.expand_path_tokens(exe_str, pack_root)
    if expanded.lower() == "python":
        return True, sys.executable
    p = Path(expanded)
    if p.is_file():
        return True, str(p)
    w = shutil.which(expanded)
    if w and "WindowsApps" not in w:
        return True, w
    return False, expanded


def probe_tcp_port(host: str, port: int, timeout: float = 0.35) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def probe_http_endpoint(url: str, headers: dict[str, str] | None = None, timeout: float = 1.5) -> tuple[bool, str]:
    req = urllib.request.Request(url, headers=headers or {}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return True, f"HTTP {resp.status} ({url})"
    except urllib.error.HTTPError as exc:
        return True, f"HTTP {exc.code} Server Alive ({url})"
    except OSError as exc:
        return False, str(exc)


def probe_stdio_jsonrpc(
    command: str,
    args: list[str],
    env_extra: dict[str, str] | None = None,
    timeout: float = 15.0,
    pack_root: Path = PACK_ROOT,
) -> tuple[bool, str]:
    exe_ok, exe_resolved = check_exe_exists(command, pack_root)
    if not exe_ok:
        return False, f"Không tìm thấy binary khởi chạy: {command}"

    env = dict(os.environ)
    env["PYTHONUTF8"] = "1"
    env["DOTNET_ROLL_FORWARD"] = "Major"
    if env_extra:
        env.update(env_extra)

    init_req = (
        json.dumps(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "astrix-winre-connector", "version": "1.2"},
                },
            }
        )
        + "\n"
    )

    try:
        run_cwd = str(Path(exe_resolved).parent) if Path(exe_resolved).is_file() else None
        proc = subprocess.Popen(
            [exe_resolved, *args],
            cwd=run_cwd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )
        collected_out: list[str] = []
        collected_err: list[str] = []
        found_event = threading.Event()

        def _read_out() -> None:
            assert proc.stdout is not None
            for ln in proc.stdout:
                collected_out.append(ln.strip())
                if '"jsonrpc"' in ln and ('"result"' in ln or '"protocolVersion"' in ln):
                    found_event.set()
                    break

        def _read_err() -> None:
            assert proc.stderr is not None
            for ln in proc.stderr:
                collected_err.append(ln.strip())

        t_out = threading.Thread(target=_read_out, daemon=True)
        t_err = threading.Thread(target=_read_err, daemon=True)
        t_out.start()
        t_err.start()

        try:
            assert proc.stdin is not None
            proc.stdin.write(init_req)
            proc.stdin.flush()
            found_event.wait(timeout=timeout)
        finally:
            try:
                proc.kill()
            except OSError:
                pass
            t_out.join(timeout=1.0)
            t_err.join(timeout=1.0)

        for line in collected_out:
            if '"jsonrpc"' in line and ('"result"' in line or '"protocolVersion"' in line):
                try:
                    obj = json.loads(line)
                    sinfo = obj.get("result", {}).get("serverInfo", {})
                    sname = sinfo.get("name", "MCP-Server")
                    sver = sinfo.get("version", "")
                    return True, f"MCP Handshake OK -> {sname} {sver}".strip()
                except ValueError:
                    return True, "MCP JSON-RPC Handshake OK"

        err_short = (collected_err or collected_out or ["Không có phản hồi JSON-RPC"])[-1][:120]
        return False, f"Chưa sẵn sàng: {err_short}"
    except OSError as exc:
        return False, str(exc)


def setup_ida_pro(ida_cfg: dict, pack_root: Path = PACK_ROOT) -> list[str]:
    logs: list[str] = []
    exe_path = Path(upstream_resolver.expand_path_tokens(ida_cfg.get("exe_path", ""), pack_root))
    if not exe_path.is_file():
        return [f"[LỖI] Không tìm thấy IDA tại: {exe_path}. Hãy sửa exe_path trong templates/mcp_apps_paths.json!"]

    ida_dir = exe_path.parent
    activate_py = Path(ida_cfg.get("idalib_activate_script") or (ida_dir / "idalib" / "python" / "py-activate-idalib.py"))
    if activate_py.is_file():
        proc = subprocess.run(
            [sys.executable, str(activate_py), "-d", str(ida_dir)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if proc.returncode != 0:
            proc = subprocess.run(
                [sys.executable, str(activate_py)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
        st = "[OK]" if proc.returncode == 0 else "[WARN]"
        logs.append(f"{st} Kích hoạt idalib cho IDA 9.4 tại: {ida_dir}")

    appdata = Path(os.environ.get("APPDATA", str(Path.home() / "AppData" / "Roaming")))
    plugins_dir = appdata / "Hex-Rays" / "IDA Pro" / "plugins"
    t_root = upstream_resolver.get_tools_root(pack_root)
    ida_pro_mcp_repo = next(
        (
            cand
            for cand in (
                t_root / "servers" / "python" / "ida-pro-mcp",
                t_root / "mcp-bins" / "ida-pro-mcp",
                upstream_resolver.resolve_repo_path("upstream/mcp-servers/ida-pro-mcp", pack_root),
            )
            if cand.is_dir()
        ),
        upstream_resolver.resolve_repo_path("upstream/mcp-servers/ida-pro-mcp", pack_root),
    )
    src_plugin_dir = ida_pro_mcp_repo / "src" / "ida_pro_mcp" / "ida_mcp"
    src_plugin_py = ida_pro_mcp_repo / "src" / "ida_pro_mcp" / "ida_mcp.py"
    try:
        plugins_dir.mkdir(parents=True, exist_ok=True)
        if src_plugin_py.is_file():
            shutil.copy2(src_plugin_py, plugins_dir / "ida_mcp.py")
        if src_plugin_dir.is_dir():
            dst_pkg = plugins_dir / "ida_mcp"
            if dst_pkg.exists():
                shutil.rmtree(dst_pkg)
            shutil.copytree(src_plugin_dir, dst_pkg)
        logs.append(f"[OK] Đã cài plugin IDA MCP GUI vào: {plugins_dir}")
    except OSError as exc:
        logs.append(f"[WARN] Không thể ghi trực tiếp vào {plugins_dir}: {exc}")

    return logs


def check_single_app_connection(
    app_key: str,
    app_cfg: dict,
    snippet_servers: dict,
    deep_stdio: bool = False,
    pack_root: Path = PACK_ROOT,
) -> tuple[bool, str, str]:
    exe_ok, exe_info = check_exe_exists(app_cfg.get("exe_path", ""), pack_root)
    # Fallback check for installer_path (e.g. Binary Ninja Free installer ready in MCP-Server-Tool)
    if not exe_ok and app_cfg.get("installer_path"):
        inst_ok, inst_info = check_exe_exists(app_cfg["installer_path"], pack_root)
        if inst_ok:
            app_badge = f"Bộ cài sẵn sàng ({inst_info})"
        else:
            app_badge = f"App=CHƯA CÓ ({exe_info})"
    else:
        app_badge = f"App={'OK' if exe_ok else 'CHƯA CÓ'} ({exe_info})"

    host = app_cfg.get("host", "127.0.0.1")
    port = int(app_cfg.get("gui_plugin_port", 0) or 0)
    alt_port = int(app_cfg.get("alt_plugin_port", 0) or app_cfg.get("idalib_port", 0) or 0)
    mode = app_cfg.get("mode", "stdio")

    if port and probe_tcp_port(host, port):
        if app_key == "ghidra" and app_cfg.get("health_url"):
            _, hmsg = probe_http_endpoint(app_cfg["health_url"])
            return True, app_badge, f"ĐÃ KẾT NỐI GUI PLUGIN -> {hmsg}"
        return True, app_badge, f"ĐÃ KẾT NỐI LIVE SOCKET -> {host}:{port}"

    if alt_port and probe_tcp_port(host, alt_port):
        return True, app_badge, f"ĐÃ KẾT NỐI LIVE SOCKET (ALT) -> {host}:{alt_port}"

    if app_key == "ida_pro" and exe_ok:
        if deep_stdio and "ida-mcp" in snippet_servers:
            srv = snippet_servers["ida-mcp"]
            ok_rpc, msg_rpc = probe_stdio_jsonrpc(srv["command"], srv["args"], srv.get("env"), timeout=15.0, pack_root=pack_root)
            if ok_rpc:
                return True, app_badge, f"ĐÃ KẾT NỐI HEADLESS IDA-MCP -> {msg_rpc}"
        return False, app_badge, f"Đã tìm thấy IDA 9.4! Chờ mở cổng GUI {host}:{port} (Ctrl+Alt+M) hoặc dùng ida-mcp stdio"

    if mode in ("stdio", "http_or_stdio") or deep_stdio:
        mcp_candidates = app_cfg.get("mcp_keys") or []
        # For http_or_stdio (e.g. angr), pick headless stdio entry when checking launcher
        chosen_mcp = next((k for k in mcp_candidates if "command" in snippet_servers.get(k, {})), mcp_candidates[0] if mcp_candidates else "")
        srv = snippet_servers.get(chosen_mcp)
        if srv and "command" in srv:
            if deep_stdio:
                ok_rpc, msg_rpc = probe_stdio_jsonrpc(
                    srv["command"], srv.get("args", []), srv.get("env"), pack_root=pack_root
                )
                return ok_rpc, app_badge, msg_rpc
            cmd_ok, cmd_loc = check_exe_exists(srv["command"], pack_root)
            if cmd_ok:
                return True, app_badge, f"MCP Server sẵn sàng ({Path(cmd_loc).name} -> {chosen_mcp})"

    if not exe_ok:
        if app_cfg.get("installer_path") and check_exe_exists(app_cfg["installer_path"], pack_root)[0]:
            return False, app_badge, f"Đã có bộ cài trong MCP-Server-Tool! Chạy bộ cài rồi mở App để bật cổng {host}:{port}"
        return False, app_badge, "Chưa tải hoặc chưa trỏ đúng tools_root trong templates/mcp_apps_paths.json"
    return False, app_badge, f"App đã có sẵn trong MCP-Server-Tool! Mở App để bật cổng {host}:{port}"


def build_full_mcp_config(apps_data: dict, pack_root: Path = PACK_ROOT) -> dict:
    uv_bin = resolve_tool("uv", "uv", pack_root)
    py_bin = sys.executable
    dotnet_bin = resolve_tool("dotnet", "dotnet", pack_root)
    npx_bin = resolve_tool("npx", "npx", pack_root)
    t_root = upstream_resolver.get_tools_root(pack_root)

    def up_path(rel_sub: str) -> str:
        return str(upstream_resolver.resolve_repo_path(rel_sub, pack_root))

    def prefer_portable_dir(tool_subs: str | tuple[str, ...], upstream_sub: str) -> str:
        subs = (tool_subs,) if isinstance(tool_subs, str) else tool_subs
        for sub in subs:
            cand = t_root / sub
            if cand.exists():
                return str(cand)
        return up_path(upstream_sub)

    def prefer_portable_file(tool_subs: str | tuple[str, ...], upstream_sub: str) -> str:
        subs = (tool_subs,) if isinstance(tool_subs, str) else tool_subs
        for sub in subs:
            cand = t_root / sub
            if cand.is_file():
                return str(cand)
        return up_path(upstream_sub)

    apps = apps_data.get("apps", {})
    ida_exe = upstream_resolver.expand_path_tokens(
        apps.get("ida_pro", {}).get("exe_path", r"C:\Program Files\IDA Professional 9.4\ida.exe"),
        pack_root,
    )
    ida_dir = str(Path(ida_exe).parent)
    ida_port = apps.get("ida_pro", {}).get("gui_plugin_port", 13337)

    gh_port = apps.get("ghidra", {}).get("gui_plugin_port", 8080)
    gh_alt_port = apps.get("ghidra", {}).get("alt_plugin_port", 8089)

    x64_port = apps.get("x64dbg", {}).get("gui_plugin_port", 9094)
    x32_port = apps.get("x64dbg", {}).get("alt_plugin_port", 9095)
    x64_tok = apps.get("x64dbg", {}).get("bearer_token", "PASTE_X64DBG_PLUGIN_BEARER_TOKEN_HERE")

    bn_port = apps.get("binary_ninja", {}).get("gui_plugin_port", 9009)
    angr_port = apps.get("angr", {}).get("gui_plugin_port", 8766)

    # Prefer pre-compiled .NET binaries in <tools_root>/servers/native/* (with legacy mcp-bins/* fallback)
    ilspy_exe = next(
        (p for p in (t_root / "servers" / "native" / "ILSpy-Mcp" / "ILSpy.Mcp.exe", t_root / "mcp-bins" / "ILSpy-Mcp" / "ILSpy.Mcp.exe") if p.is_file()),
        None,
    )
    if ilspy_exe is not None:
        ilspy_cfg = {"command": str(ilspy_exe), "args": [], "env": {"DOTNET_ROLL_FORWARD": "Major"}}
    else:
        ilspy_cfg = {
            "command": dotnet_bin,
            "args": ["run", "--project", up_path("upstream/dotnet-malware/ILSpy-Mcp/ILSpy.Mcp.csproj"), "-c", "Release"],
            "env": {"DOTNET_ROLL_FORWARD": "Major"},
        }

    dnspy_exe = next(
        (p for p in (t_root / "servers" / "native" / "dnspy-mcp" / "DnSpyMcpServer.exe", t_root / "mcp-bins" / "dnspy-mcp" / "DnSpyMcpServer.exe") if p.is_file()),
        None,
    )
    if dnspy_exe is not None:
        dnspy_cfg = {"command": str(dnspy_exe), "args": [], "env": {"DOTNET_ROLL_FORWARD": "Major"}}
    else:
        dnspy_cfg = {
            "command": dotnet_bin,
            "args": [
                "run",
                "--project",
                up_path("upstream/dotnet-malware/dnspy-mcp/src/DnSpyMcpServer/DnSpyMcpServer.csproj"),
                "-c",
                "Release",
            ],
            "env": {"DOTNET_ROLL_FORWARD": "Major"},
        }

    windbg_exe = next(
        (p for p in (t_root / "servers" / "native" / "windbg-mcp" / "WinDbgMCP.Server.exe", t_root / "mcp-bins" / "windbg-mcp" / "WinDbgMCP.Server.exe") if p.is_file()),
        None,
    )
    if windbg_exe is not None:
        windbg_cfg = {"command": str(windbg_exe), "args": [], "env": {"DOTNET_ROLL_FORWARD": "Major"}}
    else:
        windbg_cfg = {
            "command": dotnet_bin,
            "args": [
                "run",
                "--project",
                up_path("upstream/win-debug-engines/windbg-mcp/src/WinDbgMCP.Server/WinDbgMCP.Server.csproj"),
                "-c",
                "Release",
            ],
            "env": {"DOTNET_ROLL_FORWARD": "Major"},
        }

    r2mcp_exe = next(
        (p for p in (t_root / "servers" / "native" / "radare2-mcp" / "r2mcp.exe", t_root / "mcp-bins" / "radare2-mcp" / "r2mcp.exe") if p.is_file()),
        None,
    )
    r2_bin_dir = str(t_root / "apps" / "radare2" / "bin") if (t_root / "apps" / "radare2" / "bin").is_dir() else str(t_root / "radare2" / "bin")
    cli_tools_dir = str(t_root / "cli") if (t_root / "cli").is_dir() else str(t_root / "cli-tools")
    extra_path = f"{cli_tools_dir};{r2_bin_dir};{os.environ.get('PATH', '')}"

    if r2mcp_exe is not None:
        radare2_cfg = {"command": str(r2mcp_exe), "args": [], "env": {"PATH": extra_path}}
    else:
        r2pm_bin = resolve_tool("r2pm", "r2pm", pack_root)
        radare2_cfg = {"command": r2pm_bin, "args": ["-r", "r2mcp"], "env": {"PATH": extra_path}}

    revcore_portable = next(
        (p for p in (t_root / "servers" / "python" / "Reversecore_MCP", t_root / "mcp-bins" / "Reversecore_MCP") if (p / "reversecore_mcp").is_dir()),
        t_root / "servers" / "python" / "Reversecore_MCP",
    )
    revcore_env = {
        "REVERSECORE_PROFILE": "tiered",
        "REVERSECORE_SCHEMA_PROFILE": "compact",
        "PYTHONUTF8": "1",
        "PATH": extra_path,
    }
    if (revcore_portable / "reversecore_mcp").is_dir():
        revcore_env["PYTHONPATH"] = str(revcore_portable)

    return {
        "_comment": "FULL WINDOWS RE MCP CONFIG — Sinh tu dong tu templates/mcp_apps_paths.json (tu dong nhan tools_root D:\\MCP-Server-Tool va upstream_root D:\\upstream).",
        "mcpServers": {
            "ida-mcp": {
                "command": uv_bin,
                "args": [
                    "run",
                    "--no-dev",
                    "--project",
                    prefer_portable_dir(("servers/python/ida-mcp", "mcp-bins/ida-mcp"), "upstream/mcp-servers/ida-mcp"),
                    "ida-mcp",
                    "stdio",
                    "--agent=antigravity",
                ],
                "env": {"IDADIR": ida_dir, "PYTHONUTF8": "1"},
                "timeoutSeconds": 600,
            },
            "ida-pro-mcp": {
                "command": uv_bin,
                "args": [
                    "run",
                    "--directory",
                    prefer_portable_dir(("servers/python/ida-pro-mcp", "mcp-bins/ida-pro-mcp"), "upstream/mcp-servers/ida-pro-mcp"),
                    "ida-pro-mcp",
                    "--ida-rpc",
                    f"http://127.0.0.1:{ida_port}",
                ],
                "env": {"IDADIR": ida_dir, "PYTHONUTF8": "1"},
            },
            "idalib-mcp": {
                "command": uv_bin,
                "args": [
                    "run",
                    "--directory",
                    prefer_portable_dir(("servers/python/ida-pro-mcp", "mcp-bins/ida-pro-mcp"), "upstream/mcp-servers/ida-pro-mcp"),
                    "idalib-mcp",
                ],
                "env": {"IDADIR": ida_dir, "PYTHONUTF8": "1"},
            },
            "ghidra-mcp": {
                "command": uv_bin,
                "args": [
                    "run",
                    "--directory",
                    prefer_portable_dir(("servers/python/GhidraMCP", "mcp-bins/GhidraMCP"), "upstream/mcp-servers/GhidraMCP"),
                    "bridge_mcp_ghidra.py",
                    "--ghidra-server",
                    f"http://127.0.0.1:{gh_port}/",
                ],
                "env": {"PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"},
            },
            "ghidra-mcp-extended": {
                "command": uv_bin,
                "args": [
                    "run",
                    "--directory",
                    prefer_portable_dir(("servers/python/ghidra-mcp", "mcp-bins/ghidra-mcp"), "upstream/mcp-servers/ghidra-mcp"),
                    "bridge-mcp-ghidra",
                    "--transport",
                    "stdio",
                ],
                "env": {"GHIDRA_MCP_URL": f"http://127.0.0.1:{gh_alt_port}", "PYTHONIOENCODING": "utf-8"},
            },
            "x64dbg-mcp": {
                "type": "http",
                "url": f"http://127.0.0.1:{x64_port}/",
                "headers": {"Authorization": f"Bearer {x64_tok}"},
            },
            "x32dbg-mcp": {
                "type": "http",
                "url": f"http://127.0.0.1:{x32_port}/",
                "headers": {"Authorization": f"Bearer {x64_tok}"},
            },
            "x64dbg-stdio-mcp": {
                "command": py_bin,
                "args": [
                    prefer_portable_file(
                        ("servers/python/x64dbgMCP/x64dbg.py", "mcp-bins/x64dbgMCP/x64dbg.py", "mcp-bins/x64dbgMCP/x64dbgmcp.py"),
                        "upstream/mcp-servers/x64dbgMCP/src/x64dbg.py",
                    )
                ],
                "env": {"PYTHONUTF8": "1"},
            },
            "binary-ninja-mcp": {
                "command": npx_bin,
                "args": ["-y", "binary-ninja-mcp", "--host", "127.0.0.1", "--port", str(bn_port)],
            },
            "ILSpy-Mcp": ilspy_cfg,
            "dnspy-mcp": dnspy_cfg,
            "windbg-mcp": windbg_cfg,
            "Frida-MCP": {
                "command": py_bin,
                "args": [
                    prefer_portable_file(
                        ("servers/python/Frida-MCP/cli.py", "mcp-bins/Frida-MCP/cli.py"),
                        "upstream/win-debug-engines/Frida-MCP/cli.py",
                    )
                ],
                "env": {"PYTHONUTF8": "1", "PATH": extra_path},
            },
            "radare2-mcp": radare2_cfg,
            "Reversecore_MCP": {
                "command": py_bin,
                "args": ["-m", "reversecore_mcp"],
                "env": revcore_env,
            },
            "angr-mcp": {
                "type": "http",
                "url": f"http://127.0.0.1:{angr_port}/mcp",
            },
            "angr-mcp-headless": {
                "command": uv_bin,
                "args": [
                    "run",
                    "--directory",
                    prefer_portable_dir(("servers/python/angr-mcp", "mcp-bins/angr-mcp"), "upstream/python-re/angr_mcp"),
                    "angr-mcp-dev-server",
                ],
                "env": {"PYTHONUTF8": "1"},
            },
            "rea": {
                "command": npx_bin,
                "args": ["-y", "@morluto/rea-mcp"],
            },
        },
    }


def launch_and_wait_for_app(
    app_key: str,
    app_cfg: dict,
    snippet_servers: dict,
    target_binary: str = "",
    launch: bool = False,
    wait_seconds: int = 0,
    deep_stdio: bool = False,
    pack_root: Path = PACK_ROOT,
) -> int:
    exe_path_str = app_cfg.get("exe_path", "")
    exe_ok, exe_resolved = check_exe_exists(exe_path_str, pack_root)

    if launch:
        if not exe_ok:
            print(f"[LỖI] Không tìm thấy đường dẫn thực thi '{exe_resolved}' cho {app_key}.")
            print("      -> Hãy chạy .\\connect_mcp.ps1 -DownloadTools hoặc kiểm tra tools_root trong templates/mcp_apps_paths.json!")
            return 1
        cmd = [exe_resolved]
        if target_binary:
            cmd.append(target_binary)
        print(f"[KHỞI ĐỘNG] Đang mở ứng dụng thật: {' '.join(cmd)}")
        subprocess.Popen(cmd, cwd=str(Path(exe_resolved).parent) if Path(exe_resolved).is_file() else None)

    deadline = time.time() + max(0, wait_seconds)
    attempt = 0
    while True:
        attempt += 1
        connected, app_badge, detail = check_single_app_connection(
            app_key, app_cfg, snippet_servers, deep_stdio=deep_stdio, pack_root=pack_root
        )
        if connected:
            print(f"\n[THÀNH CÔNG] {app_cfg['title']} ĐÃ NHẬN KẾT NỐI MCP VỚI AI!")
            print(f"  - Ứng dụng : {app_badge}")
            print(f"  - Kết nối  : {detail}")
            print(f"  - MCP Keys : {', '.join(app_cfg.get('mcp_keys', []))}")
            return 0

        if time.time() >= deadline:
            print(f"\n[CHƯA KẾT NỐI] {app_cfg['title']}")
            print(f"  - Ứng dụng  : {app_badge}")
            print(f"  - Trạng thái: {detail}")
            print(f"  - Hướng dẫn : {app_cfg.get('how_to_enable_in_app', '')}")
            return 1

        if attempt == 1:
            print(f"[ĐANG CHỜ] Đang đợi {app_cfg['title']} mở cổng kết nối tới AI (tối đa {wait_seconds}s)...")
            print(f"           Gợi ý: {app_cfg.get('how_to_enable_in_app', '')}")
        else:
            print(f"  ... vẫn đang dò kết nối ({int(deadline - time.time())}s còn lại)")
        time.sleep(2.0)


def merge_into_client_mcp_config(dest_cfg: Path, generated: dict, selected_keys: list[str] | None = None) -> int:
    existing: dict = {}
    if dest_cfg.is_file():
        bak = Path(f"{dest_cfg}.bak")
        if not bak.exists():
            shutil.copy2(dest_cfg, bak)
        existing = json.loads(dest_cfg.read_text(encoding="utf-8"))
    existing.setdefault("mcpServers", {})
    src_servers = generated["mcpServers"]
    keys_to_copy = selected_keys or list(src_servers.keys())
    added = 0
    for k in keys_to_copy:
        if k in src_servers:
            existing["mcpServers"][k] = src_servers[k]
            added += 1
    write_utf8(dest_cfg, json.dumps(existing, ensure_ascii=False, indent=2) + "\n")
    print(f"[THÀNH CÔNG] Đã ghép {added} cấu hình MCP vào {dest_cfg} (có sao lưu .bak an toàn).")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    ap = argparse.ArgumentParser(
        description="Kết nối & quản lý gói MCP-Server-Tool di động (Ghidra, x64dbg, dnSpy, ILSpy, WinDbg, Radare2...) + IDA Pro 9.4"
    )
    ap.add_argument("--app", type=str, default="all", help="Chọn app: ida, ghidra, x64dbg, binja, dnspy, ilspy, windbg, radare2, frida, angr, reversecore, rea, hoặc all")
    ap.add_argument("--set-path", type=str, default="", help="Cập nhật đường dẫn .exe/.bat riêng cho 1 --app")
    ap.add_argument("--set-tools-root", type=str, default="", help="Đổi thư mục MCP-Server-Tool sang ổ khác (ví dụ: --set-tools-root \"D:\\MCP-Server-Tool\")")
    ap.add_argument("--set-upstream", type=str, default="", help="Đổi thư mục 36 repo upstream sang ổ khác (ví dụ: --set-upstream \"D:\\upstream\")")
    ap.add_argument("--download-tools", action="store_true", help="Tải & đóng gói toàn bộ 11 tool (trừ IDA Pro) vào thư mục MCP-Server-Tool")
    ap.add_argument("--setup", action="store_true", help="Tự động cài plugin / kích hoạt idalib cho ứng dụng")
    ap.add_argument("--launch", action="store_true", help="Tự động mở ứng dụng thật ngoài máy")
    ap.add_argument("--binary", type=str, default="", help="Đường dẫn file .exe/.dll/.sys muốn mở sẵn")
    ap.add_argument("--wait", type=int, default=0, help="Số giây chờ lặp liên tục đến khi máy nhận kết nối với AI thì báo THÀNH CÔNG")
    ap.add_argument("--handshake", action="store_true", help="Thực hiện bắt tay JSON-RPC 2.0 initialize thật với MCP stdio server")
    ap.add_argument("--export-config", action="store_true", help="Chỉ xuất duy nhất file templates/mcp-winre-snippet.json (không in báo cáo thừa)")
    ap.add_argument("--status", action="store_true", help="In thêm bảng báo cáo trạng thái 12 App khi dùng cùng --export-config")
    ap.add_argument("--merge-to", type=str, default="", help="Đường dẫn file mcp_config.json của IDE để ghép tự động")
    ap.add_argument("--json", action="store_true", help="Xuất kết quả kiểm tra dạng JSON gọn")
    args = ap.parse_args()

    apps_data = json.loads(APPS_CONFIG_PATH.read_text(encoding="utf-8"))
    apps_map: dict[str, dict] = apps_data["apps"]

    target_key = "all" if args.app.lower() == "all" else APP_ALIASES.get(args.app.lower(), args.app.lower())
    if target_key != "all" and target_key not in apps_map:
        print(f"[LỖI] Không nhận diện được tên app '{args.app}'. Các tên hợp lệ: {', '.join(sorted(apps_map.keys()))}")
        return 1

    if args.set_tools_root:
        apps_data["tools_root"] = args.set_tools_root
        write_utf8(APPS_CONFIG_PATH, json.dumps(apps_data, ensure_ascii=False, indent=2) + "\n")
        p_tools, tot_tools, resolved_tr = upstream_resolver.count_present_portable_tools(PACK_ROOT)
        print(f"[OK] Đã trỏ tools_root -> {resolved_tr} ({p_tools}/{tot_tools} portable apps sẵn sàng)")

    if args.set_upstream:
        apps_data["upstream_root"] = args.set_upstream
        write_utf8(APPS_CONFIG_PATH, json.dumps(apps_data, ensure_ascii=False, indent=2) + "\n")
        present_cnt, total_cnt, resolved_up = upstream_resolver.count_present_upstream_repos(PACK_ROOT)
        print(f"[OK] Đã trỏ upstream_root -> {resolved_up} ({present_cnt}/{total_cnt} repos hiện diện)")

    if args.set_path:
        if target_key == "all":
            print("[LỖI] Khi dùng --set-path phải chỉ rõ --app")
            return 1
        apps_map[target_key]["exe_path"] = args.set_path
        write_utf8(APPS_CONFIG_PATH, json.dumps(apps_data, ensure_ascii=False, indent=2) + "\n")
        print(f"[OK] Đã lưu đường dẫn {target_key} = {args.set_path} vào templates/mcp_apps_paths.json")

    if args.download_tools:
        dl_script = PACK_ROOT / "tools" / "download_mcp_tools.py"
        rc = subprocess.call([sys.executable, str(dl_script)])
        if rc != 0:
            return rc

    generated_cfg = build_full_mcp_config(apps_data, PACK_ROOT)
    did_export = bool(args.export_config or args.set_path or args.set_upstream or args.set_tools_root or args.download_tools)
    if did_export:
        write_utf8(SNIPPET_OUT_PATH, json.dumps(generated_cfg, ensure_ascii=False, indent=2) + "\n")

    if args.merge_to:
        sel = apps_map[target_key]["mcp_keys"] if target_key != "all" else None
        return merge_into_client_mcp_config(Path(os.path.expanduser(args.merge_to)).resolve(), generated_cfg, sel)

    # Single-File Silent Export (chống ngốn token): khi chỉ xuất file cấu hình/đổi đường dẫn, không in bảng báo cáo 35 dòng thừa
    if (
        did_export
        and not args.status
        and not args.json
        and not args.setup
        and not args.launch
        and not args.handshake
        and args.wait == 0
        and target_key == "all"
    ):
        print(f"OK: {SNIPPET_OUT_PATH}")
        return 0

    if did_export and not args.json:
        print(f"[OK] Đã đồng bộ 18 cấu hình MCP tại: {SNIPPET_OUT_PATH}")

    if args.setup:
        if target_key in ("ida_pro", "all"):
            for ln in setup_ida_pro(apps_map["ida_pro"], PACK_ROOT):
                print(ln)

    if target_key != "all":
        return launch_and_wait_for_app(
            app_key=target_key,
            app_cfg=apps_map[target_key],
            snippet_servers=generated_cfg["mcpServers"],
            target_binary=args.binary,
            launch=args.launch,
            wait_seconds=args.wait,
            deep_stdio=args.handshake,
            pack_root=PACK_ROOT,
        )

    summary_rows: list[dict] = []
    for k, cfg in apps_map.items():
        ok, app_badge, detail = check_single_app_connection(
            k, cfg, generated_cfg["mcpServers"], deep_stdio=args.handshake, pack_root=PACK_ROOT
        )
        summary_rows.append(
            {
                "app": k,
                "title": cfg["title"],
                "connected": ok,
                "exe_status": app_badge,
                "detail": detail,
                "mcp_keys": cfg.get("mcp_keys", []),
            }
        )

    present_up, total_up, active_up_root = upstream_resolver.count_present_upstream_repos(PACK_ROOT)
    present_tools, total_tools, active_tools_root = upstream_resolver.count_present_portable_tools(PACK_ROOT)
    if args.json:
        print(
            json.dumps(
                {
                    "tools_root": str(active_tools_root),
                    "portable_tools_present": present_tools,
                    "portable_tools_total": total_tools,
                    "upstream_root": str(active_up_root),
                    "upstream_repos_present": present_up,
                    "upstream_repos_total": total_up,
                    "total": len(summary_rows),
                    "apps": summary_rows,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    print("=== TRẠNG THÁI KẾT NỐI 12 APP RE THẬT & GÓI MCP-SERVER-TOOL VỚI AI ===")
    print(f"Gói MCP-Server-Tool    : {active_tools_root} ({present_tools}/{total_tools} portable apps)")
    if present_up == 0 and (PACK_ROOT / "companion-skills").is_dir():
        comp_cnt = len([d for d in (PACK_ROOT / "companion-skills").iterdir() if d.is_dir()])
        print(f"Chế độ gọn nhẹ (Slim)  : Đã xóa upstream nặng (-638 MB) | Giữ lại {comp_cnt} companion-skills/ tinh hoa")
    else:
        print(f"Thư mục 36 Upstream    : {active_up_root} ({present_up}/{total_up} repos)")
    print(f"File JSON đầy đủ 18 MCP: {SNIPPET_OUT_PATH}\n")
    ok_count = 0
    for r in summary_rows:
        tag = "[THÀNH CÔNG]" if r["connected"] else "[CHỜ MỞ APP]"
        if r["connected"]:
            ok_count += 1
        print(f"  {tag:<14} {r['app']:<13} | {r['exe_status']}")
        print(f"                 -> {r['detail']} (MCP: {', '.join(r['mcp_keys'])})")

    print(f"\nTổng kết: {ok_count}/{len(summary_rows)} kênh MCP sẵn sàng nối với AI.")
    print("Khi chuyển MCP-Server-Tool sang ổ D, chạy 1 lệnh duy nhất:")
    print('  .\\connect_mcp.ps1 -SetToolsRoot "D:\\MCP-Server-Tool"')
    return 0


if __name__ == "__main__":
    sys.exit(main())

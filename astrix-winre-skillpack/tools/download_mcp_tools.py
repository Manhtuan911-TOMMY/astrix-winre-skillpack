#!/usr/bin/env python3
# tools/download_mcp_tools.py
"""Download & build all 11 non-IDA RE Apps + MCP Server binaries + CLI accelerators into portable MCP-Server-Tool/."""

from __future__ import annotations

import argparse
import json
import lzma
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACK_ROOT / "tools"))

import upstream_resolver  # noqa: E402

UA_HEADERS = {
    "User-Agent": "astrix-winre-skillpack-downloader/1.2",
    "Accept": "application/vnd.github+json",
}


def write_utf8(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)


def github_latest_asset(repo: str, pattern: str) -> tuple[str, str]:
    api_url = f"https://api.github.com/repos/{repo}/releases/latest"
    req = urllib.request.Request(api_url, headers=UA_HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        rel = json.loads(resp.read().decode("utf-8"))
    rx = re.compile(pattern, re.IGNORECASE)
    for asset in rel.get("assets", []):
        name = asset.get("name", "")
        if rx.search(name):
            return name, asset["browser_download_url"]
    # Fallback: check recent releases list (including pre-releases / snapshots like x64dbg)
    list_url = f"https://api.github.com/repos/{repo}/releases?per_page=5"
    req2 = urllib.request.Request(list_url, headers=UA_HEADERS)
    with urllib.request.urlopen(req2, timeout=30) as resp2:
        rels = json.loads(resp2.read().decode("utf-8"))
    for r in rels:
        for asset in r.get("assets", []):
            name = asset.get("name", "")
            if rx.search(name):
                return name, asset["browser_download_url"]
    raise RuntimeError(f"No matching asset /{pattern}/ found in {repo}")


def download_url(url: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_file() and dest.stat().st_size > 1024:
        return dest
    req = urllib.request.Request(url, headers={"User-Agent": UA_HEADERS["User-Agent"]})
    with urllib.request.urlopen(req, timeout=300) as resp, dest.open("wb") as out:
        shutil.copyfileobj(resp, out, length=262144)
    return dest


def extract_zip_flatten(zip_path: Path, dest_dir: Path) -> None:
    tmp_extract = dest_dir.parent / f"_tmp_{dest_dir.name}"
    if tmp_extract.exists():
        shutil.rmtree(tmp_extract)
    tmp_extract.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(tmp_extract)

    entries = list(tmp_extract.iterdir())
    src_root = entries[0] if len(entries) == 1 and entries[0].is_dir() else tmp_extract
    if dest_dir.exists():
        shutil.rmtree(dest_dir)
    dest_dir.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src_root), str(dest_dir))
    if tmp_extract.exists():
        shutil.rmtree(tmp_extract, ignore_errors=True)


def find_and_copy_single_exe(zip_path: Path, exe_name: str, out_dir: Path) -> Path | None:
    out_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.namelist():
            if Path(member).name.lower() == exe_name.lower():
                target = out_dir / exe_name
                with zf.open(member) as src, target.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
                return target
    return None


def patch_runtimeconfig_rollforward(out_dir: Path) -> None:
    for rc_file in out_dir.glob("*.runtimeconfig.json"):
        try:
            data = json.loads(rc_file.read_text(encoding="utf-8"))
            ro = data.setdefault("runtimeOptions", {})
            ro["rollForward"] = "Major"
            write_utf8(rc_file, json.dumps(data, indent=2) + "\n")
        except (OSError, ValueError):
            pass


def build_dotnet_mcp(csproj: Path, out_dir: Path, label: str) -> str:
    dotnet = shutil.which("dotnet") or r"C:\Program Files\dotnet\dotnet.exe"
    if not Path(dotnet).is_file() or not csproj.is_file():
        return f"[WARN] {label}: thiếu dotnet hoặc {csproj}"

    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        dotnet,
        "build",
        str(csproj),
        "-c",
        "Release",
        "-o",
        str(out_dir),
        "-p:RollForward=Major",
        "--nologo",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        # Fallback: override TargetFramework to net10.0 when machine only has .NET 10+ SDK
        cmd_fb = [*cmd, "-p:TargetFramework=net10.0"]
        proc = subprocess.run(cmd_fb, capture_output=True, text=True, encoding="utf-8", errors="replace")

    patch_runtimeconfig_rollforward(out_dir)
    example_cfg = csproj.parent / "appsettings.example.json"
    if example_cfg.is_file() and not (out_dir / "appsettings.json").is_file():
        shutil.copy2(example_cfg, out_dir / "appsettings.json")
    if proc.returncode == 0:
        return f"[OK] Đã build {label} -> {out_dir}"
    err_tail = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip().splitlines()[-1:]
    return f"[WARN] Build {label}: {err_tail[0] if err_tail else 'failed'}"


def copy_portable_mcp_sources(tools_root: Path, pack_root: Path) -> list[str]:
    logs: list[str] = []
    py_servers = tools_root / "servers" / "python"
    native_servers = tools_root / "servers" / "native"
    cli_dir = tools_root / "cli"
    py_servers.mkdir(parents=True, exist_ok=True)
    native_servers.mkdir(parents=True, exist_ok=True)
    cli_dir.mkdir(parents=True, exist_ok=True)
    ignore_fn = shutil.ignore_patterns(".git", "__pycache__", "*.pyc", "tests", "artifacts", "node_modules", ".venv")

    # 1. Python MCP bridges & servers -> MCP-Server-Tool/servers/python/
    for sub_name, up_rel in (
        ("GhidraMCP", "upstream/mcp-servers/GhidraMCP"),
        ("ghidra-mcp", "upstream/mcp-servers/ghidra-mcp"),
        ("ida-mcp", "upstream/mcp-servers/ida-mcp"),
        ("ida-pro-mcp", "upstream/mcp-servers/ida-pro-mcp"),
        ("x64dbgMCP", "upstream/mcp-servers/x64dbgMCP/src"),
        ("Frida-MCP", "upstream/win-debug-engines/Frida-MCP"),
        ("angr-mcp", "upstream/python-re/angr_mcp"),
        ("Reversecore_MCP", "upstream/python-re/Reversecore_MCP"),
    ):
        src = upstream_resolver.resolve_repo_path(up_rel, pack_root)
        dst = py_servers / sub_name
        if src.is_dir():
            shutil.copytree(src, dst, ignore=ignore_fn, dirs_exist_ok=True)
            logs.append(f"[OK] Đóng gói portable MCP source: {sub_name}")

    # 2. Binary Ninja MCP plugin -> MCP-Server-Tool/apps/BinaryNinja/plugins/binary_ninja_mcp
    bn_src = upstream_resolver.resolve_repo_path("upstream/win-debug-engines/binary_ninja_mcp", pack_root)
    bn_dst = tools_root / "apps" / "BinaryNinja" / "plugins" / "binary_ninja_mcp"
    if bn_src.is_dir():
        bn_dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(bn_src, bn_dst, ignore=ignore_fn, dirs_exist_ok=True)
        logs.append("[OK] Đóng gói plugin Binary Ninja MCP")

    # Patch Frida-MCP cli.py for both mcp 1.x (FastMCP) and mcp 2.x (MCPServer) compatibility
    frida_cli = py_servers / "Frida-MCP" / "cli.py"
    if frida_cli.is_file():
        ftxt = frida_cli.read_text(encoding="utf-8", errors="replace")
        old_imp = "from mcp.server.fastmcp import FastMCP, Context"
        new_imp = (
            "try:\n"
            "    from mcp.server.fastmcp import FastMCP, Context\n"
            "except ImportError:\n"
            "    from mcp.server.mcpserver import MCPServer as FastMCP, Context"
        )
        if old_imp in ftxt and "mcp.server.mcpserver" not in ftxt:
            write_utf8(frida_cli, ftxt.replace(old_imp, new_imp, 1))

    # 3. Portable .cmd launchers using %~dp0 (100% drive-independent when moved to D:\MCP-Server-Tool!)
    write_utf8(
        py_servers / "angr-mcp" / "run_angr_mcp.cmd",
        "@echo off\r\n"
        "set UV_EXE=uv\r\n"
        "if exist \"%USERPROFILE%\\.local\\bin\\uv.exe\" set \"UV_EXE=%USERPROFILE%\\.local\\bin\\uv.exe\"\r\n"
        "\"%UV_EXE%\" run --directory \"%~dp0\" angr-mcp-dev-server %*\r\n",
    )
    write_utf8(
        py_servers / "Reversecore_MCP" / "run_reversecore_mcp.cmd",
        "@echo off\r\n"
        "set REVERSECORE_PROFILE=tiered\r\n"
        "set REVERSECORE_SCHEMA_PROFILE=compact\r\n"
        "set PYTHONPATH=%~dp0\r\n"
        "set \"PATH=%~dp0..\\..\\..\\cli;%~dp0..\\..\\..\\apps\\radare2\\bin;%PATH%\"\r\n"
        "set PY_EXE=python\r\n"
        "if exist \"%LOCALAPPDATA%\\Python\\bin\\python.exe\" set \"PY_EXE=%LOCALAPPDATA%\\Python\\bin\\python.exe\"\r\n"
        "\"%PY_EXE%\" -m reversecore_mcp %*\r\n",
    )
    write_utf8(
        native_servers / "rea" / "run_rea_mcp.cmd",
        "@echo off\r\nnpx -y @morluto/rea-mcp %*\r\n",
    )
    write_utf8(
        cli_dir / "frida.cmd",
        "@echo off\r\n"
        "set PY_EXE=python\r\n"
        "if exist \"%LOCALAPPDATA%\\Python\\bin\\python.exe\" set \"PY_EXE=%LOCALAPPDATA%\\Python\\bin\\python.exe\"\r\n"
        "\"%PY_EXE%\" -m frida_tools.repl %*\r\n",
    )
    return logs


def task_ghidra_and_plugin(tools_root: Path, dl_cache: Path) -> str:
    gh_dir = tools_root / "apps" / "ghidra"
    if not (gh_dir / "ghidraRun.bat").is_file():
        aname, aurl = github_latest_asset("NationalSecurityAgency/ghidra", r"ghidra_.*_PUBLIC_.*\.zip$")
        zpath = download_url(aurl, dl_cache / aname)
        extract_zip_flatten(zpath, gh_dir)

    # Download GhidraMCP release plugin zip into Ghidra/Extensions
    ext_dir = gh_dir / "Ghidra" / "Extensions"
    ext_dir.mkdir(parents=True, exist_ok=True)
    pname, purl = github_latest_asset("LaurieWired/GhidraMCP", r"GhidraMCP.*\.zip$")
    pz = download_url(purl, ext_dir / pname)
    with zipfile.ZipFile(pz, "r") as zf:
        zf.extractall(ext_dir)
    return f"[OK] Ghidra + GhidraMCP Extension -> {gh_dir}"


def task_x64dbg_and_plugin(tools_root: Path, dl_cache: Path) -> str:
    xdir = tools_root / "apps" / "x64dbg"
    if not (xdir / "release" / "x64" / "x64dbg.exe").is_file():
        aname, aurl = github_latest_asset("x64dbg/x64dbg", r"snapshot_.*\.zip$")
        zpath = download_url(aurl, dl_cache / aname)
        with zipfile.ZipFile(zpath, "r") as zf:
            zf.extractall(xdir)

    # Install duty1g/x64dbg-mcp-server .dp64 & .dp32 plugins
    try:
        pname, purl = github_latest_asset("duty1g/x64dbg-mcp-server", r"\.(zip|dp64)$")
        pfile = download_url(purl, dl_cache / pname)
        p64_dir = xdir / "release" / "x64" / "plugins"
        p32_dir = xdir / "release" / "x32" / "plugins"
        p64_dir.mkdir(parents=True, exist_ok=True)
        p32_dir.mkdir(parents=True, exist_ok=True)
        if pfile.suffix.lower() == ".dp64":
            shutil.copy2(pfile, p64_dir / pfile.name)
        else:
            with zipfile.ZipFile(pfile, "r") as zf:
                for m in zf.namelist():
                    low = m.lower()
                    if low.endswith(".dp64"):
                        with zf.open(m) as s, (p64_dir / Path(m).name).open("wb") as d:
                            shutil.copyfileobj(s, d)
                    elif low.endswith(".dp32"):
                        with zf.open(m) as s, (p32_dir / Path(m).name).open("wb") as d:
                            shutil.copyfileobj(s, d)
    except Exception as exc:
        return f"[WARN] x64dbg tải xong, plugin MCP cảnh báo: {exc}"
    return f"[OK] x64dbg + x64dbg-mcp-server plugin (.dp64/.dp32) -> {xdir}"


def task_dnspy(tools_root: Path, dl_cache: Path) -> str:
    ddir = tools_root / "apps" / "dnSpy"
    if not (ddir / "dnSpy.exe").is_file():
        aname, aurl = github_latest_asset("dnSpyEx/dnSpy", r"dnSpy-net-win64\.zip$")
        zpath = download_url(aurl, dl_cache / aname)
        extract_zip_flatten(zpath, ddir)
    return f"[OK] dnSpyEx Win64 -> {ddir}"


def task_ilspy(tools_root: Path, dl_cache: Path) -> str:
    idir = tools_root / "apps" / "ILSpy"
    if not (idir / "ILSpy.exe").is_file():
        if idir.exists():
            shutil.rmtree(idir, ignore_errors=True)
        aname, aurl = github_latest_asset(
            "icsharpcode/ILSpy",
            r"ILSpy_(?:binaries|selfcontained).*\.zip$",
        )
        zpath = download_url(aurl, dl_cache / aname)
        extract_zip_flatten(zpath, idir)
    return f"[OK] ILSpy Portable -> {idir}"


def task_radare2_and_mcp(tools_root: Path, dl_cache: Path) -> str:
    rdir = tools_root / "apps" / "radare2"
    if not (rdir / "bin" / "radare2.exe").is_file():
        aname, aurl = github_latest_asset("radareorg/radare2", r"radare2-.*-w64\.zip$")
        zpath = download_url(aurl, dl_cache / aname)
        extract_zip_flatten(zpath, rdir)

    r2mcp_dir = tools_root / "servers" / "native" / "radare2-mcp"
    r2mcp_dir.mkdir(parents=True, exist_ok=True)
    if not (r2mcp_dir / "r2mcp.exe").is_file():
        try:
            mname, murl = github_latest_asset("radareorg/radare2-mcp", r"(w64|win|windows).*\.zip$")
            mz = download_url(murl, dl_cache / mname)
            find_and_copy_single_exe(mz, "r2mcp.exe", r2mcp_dir)
        except Exception:
            pass
    return f"[OK] Radare2 Win64 -> {rdir}"


def task_binary_ninja_free(tools_root: Path, dl_cache: Path) -> str:
    bndir = tools_root / "apps" / "BinaryNinja"
    bndir.mkdir(parents=True, exist_ok=True)
    inst = bndir / "binaryninja_free_win64.exe"
    if not inst.is_file():
        download_url("https://cdn.binary.ninja/installers/binaryninja_free_win64.exe", inst)
    return f"[OK] Binary Ninja Free Win64 + MCP Plugin -> {bndir}"


def task_frida_server_vm(tools_root: Path, dl_cache: Path) -> str:
    fdir = tools_root / "cli"
    fdir.mkdir(parents=True, exist_ok=True)
    out_exe = fdir / "frida-server-windows-x86_64.exe"
    if not out_exe.is_file():
        aname, aurl = github_latest_asset("frida/frida", r"frida-server-.*-windows-x86_64\.exe\.xz$")
        xz_path = download_url(aurl, dl_cache / aname)
        with lzma.open(xz_path, "rb") as src, out_exe.open("wb") as dst:
            shutil.copyfileobj(src, dst)
    return f"[OK] Frida-Server Windows x64 -> {out_exe}"


def task_cli_accelerators(tools_root: Path, dl_cache: Path) -> str:
    cdir = tools_root / "cli"
    cdir.mkdir(parents=True, exist_ok=True)
    done: list[str] = []

    # 1. Detect It Easy CLI (diec.exe)
    try:
        if not (cdir / "diec.cmd").is_file() and not (cdir / "die_portable" / "diec.exe").is_file():
            dn, du = github_latest_asset("horsicq/DIE-engine", r"die_win64_portable_.*\.zip$")
            dz = download_url(du, dl_cache / dn)
            extract_zip_flatten(dz, cdir / "die_portable")
            diec_src = cdir / "die_portable" / "diec.exe"
            if diec_src.is_file():
                write_utf8(cdir / "diec.cmd", "@echo off\r\n\"%~dp0die_portable\\diec.exe\" %*\r\n")
                done.append("diec")
    except Exception:
        pass

    # 2. Mandiant CAPA standalone (capa.exe)
    try:
        if not (cdir / "capa.exe").is_file():
            cn, cu = github_latest_asset("mandiant/capa", r"capa-.*-windows\.zip$")
            cz = download_url(cu, dl_cache / cn)
            if find_and_copy_single_exe(cz, "capa.exe", cdir):
                done.append("capa.exe")
    except Exception:
        pass

    # 3. Mandiant FLOSS standalone (floss.exe)
    try:
        if not (cdir / "floss.exe").is_file():
            fn, fu = github_latest_asset("mandiant/flare-floss", r"floss-.*-windows\.zip$")
            fz = download_url(fu, dl_cache / fn)
            if find_and_copy_single_exe(fz, "floss.exe", cdir):
                done.append("floss.exe")
    except Exception:
        pass

    # 4. RTK Rust Token Killer (rtk.exe)
    try:
        if not (cdir / "rtk.exe").is_file():
            rn, ru = github_latest_asset("rtk-ai/rtk", r"rtk-.*x86_64-pc-windows-msvc\.zip$")
            rz = download_url(ru, dl_cache / rn)
            if find_and_copy_single_exe(rz, "rtk.exe", cdir):
                done.append("rtk.exe")
    except Exception:
        pass

    return f"[OK] CLI Accelerators ({', '.join(done) or 'already present'}) -> {cdir}"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    ap = argparse.ArgumentParser(description="Tải & build trọn bộ 11 tool RE + MCP Server (trừ IDA Pro) vào MCP-Server-Tool/")
    ap.add_argument("--dest", type=str, default="", help="Thư mục đích tùy chọn (mặc định đọc tools_root từ templates/mcp_apps_paths.json)")
    ap.add_argument("--keep-cache", action="store_true", help="Giữ lại file .zip tạm sau khi giải nén")
    args = ap.parse_args()

    if args.dest:
        tools_root = Path(os.path.expanduser(args.dest)).resolve()
    else:
        tools_root = upstream_resolver.get_tools_root(PACK_ROOT)

    dl_cache = tools_root / "_download_cache"
    tools_root.mkdir(parents=True, exist_ok=True)
    dl_cache.mkdir(parents=True, exist_ok=True)

    print(f"=== BẮT ĐẦU TẢI & ĐÓNG GÓI TRỌN BỘ TOOL VÀO: {tools_root} (TRỪ IDA PRO) ===")

    # Step A: Copy & wrap local portable MCP Python/Node bridges
    for line in copy_portable_mcp_sources(tools_root, PACK_ROOT):
        print(" ", line)

    # Step B: Build 3 .NET MCP servers into standalone binaries inside MCP-Server-Tool/servers/native/
    dotnet_jobs = [
        (
            upstream_resolver.resolve_repo_path("upstream/dotnet-malware/ILSpy-Mcp/ILSpy.Mcp.csproj", PACK_ROOT),
            tools_root / "servers" / "native" / "ILSpy-Mcp",
            "ILSpy-Mcp (.NET)",
        ),
        (
            upstream_resolver.resolve_repo_path(
                "upstream/dotnet-malware/dnspy-mcp/src/DnSpyMcpServer/DnSpyMcpServer.csproj", PACK_ROOT
            ),
            tools_root / "servers" / "native" / "dnspy-mcp",
            "dnspy-mcp (.NET)",
        ),
        (
            upstream_resolver.resolve_repo_path(
                "upstream/win-debug-engines/windbg-mcp/src/WinDbgMCP.Server/WinDbgMCP.Server.csproj", PACK_ROOT
            ),
            tools_root / "servers" / "native" / "windbg-mcp",
            "windbg-mcp (.NET DbgEng)",
        ),
    ]
    for csproj, out_d, lbl in dotnet_jobs:
        print(" ", build_dotnet_mcp(csproj, out_d, lbl))

    # Step C: Install lightweight Python MCP runtime dependencies (mcp, frida, frida-tools)
    pip_proc = subprocess.run(
        [sys.executable, "-m", "pip", "install", "--quiet", "mcp", "frida", "frida-tools"],
        capture_output=True,
        text=True,
    )
    print(" ", "[OK] Python runtime packages (mcp, frida, frida-tools)" if pip_proc.returncode == 0 else f"[WARN] pip: {pip_proc.stderr[:120]}")

    # Step D: Parallel download & extraction of portable RE Apps & plugins from official GitHub Releases
    tasks = [
        ("Ghidra + GhidraMCP", task_ghidra_and_plugin),
        ("x64dbg + x64dbg-mcp", task_x64dbg_and_plugin),
        ("dnSpyEx Win64", task_dnspy),
        ("ILSpy Portable", task_ilspy),
        ("Radare2 + r2mcp", task_radare2_and_mcp),
        ("Binary Ninja Free", task_binary_ninja_free),
        ("Frida-Server Win64", task_frida_server_vm),
        ("DIE/CAPA/FLOSS/RTK", task_cli_accelerators),
    ]

    with ThreadPoolExecutor(max_workers=4) as pool:
        fut_map = {pool.submit(fn, tools_root, dl_cache): title for title, fn in tasks}
        for fut in as_completed(fut_map):
            title = fut_map[fut]
            try:
                print(" ", fut.result())
            except Exception as exc:
                print(f"  [WARN] {title}: {exc}")

    if not args.keep_cache and dl_cache.exists():
        shutil.rmtree(dl_cache, ignore_errors=True)

    print(f"\n=== HOÀN TẤT ĐÓNG GÓI MCP-SERVER-TOOL TẠI: {tools_root} ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())

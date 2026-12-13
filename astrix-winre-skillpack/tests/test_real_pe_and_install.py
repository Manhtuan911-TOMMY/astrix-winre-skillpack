#!/usr/bin/env python3
# tests/test_real_pe_and_install.py
"""Smoke-test Python-First scripts on real Windows PE32+ (notepad.exe) and verify Safe-Merge GEMINI.md installer."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parent.parent


class TestRealPeAndSafeMergeInstall(unittest.TestCase):
    def test_gemini_md_lists_all_32_explicit_skill_names(self) -> None:
        manifest = json.loads((PACK_ROOT / "pack-manifest.json").read_text(encoding="utf-8"))
        gemini_text = (PACK_ROOT / "antigravity" / "GEMINI.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(gemini_text.splitlines()), 160)
        for skill in manifest["skills"]:
            self.assertIn(f"`{skill['name']}`", gemini_text, f"Missing explicit skill {skill['name']} in GEMINI.md")

    def test_real_windows_notepad_pe_triage_and_quick_scan(self) -> None:
        notepad = Path(r"C:\Windows\System32\notepad.exe")
        if not notepad.is_file():
            self.skipTest(r"C:\Windows\System32\notepad.exe not present on this host")

        pe_triage = PACK_ROOT / "skills" / "astrix-win-pe-triage" / "scripts" / "pe_triage.py"
        quick_scan = PACK_ROOT / "skills" / "astrix-win-python-re-offload" / "scripts" / "py_quick_scan.py"

        p1 = subprocess.run(
            [sys.executable, str(pe_triage), str(notepad)],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(p1.returncode, 0, f"pe_triage.py failed: {p1.stderr}")
        lines1 = p1.stdout.strip().splitlines()
        self.assertLessEqual(len(lines1), 40)
        d1 = json.loads(p1.stdout)
        self.assertIn("PE32+", d1["format"])
        self.assertEqual(len(d1["sha256"]), 64)

        p2 = subprocess.run(
            [sys.executable, str(quick_scan), str(notepad)],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(p2.returncode, 0, f"py_quick_scan.py failed: {p2.stderr}")
        lines2 = p2.stdout.strip().splitlines()
        self.assertLessEqual(len(lines2), 40)
        d2 = json.loads(p2.stdout)
        self.assertEqual(d2["sha256"], d1["sha256"])

    def test_safe_merge_gemini_preserve_legacy_no_duplicate_and_uninstall(self) -> None:
        installer = PACK_ROOT / "install.py"
        legacy_content = (
            "# Astrix-RE Cross-Platform Orchestrator (Existing User Rules)\n\n"
            "- Keep mobile & Linux reverse-engineering rules untouched.\n"
            "- Custom user workflow alpha-01.\n"
        )

        with tempfile.TemporaryDirectory() as tmp:
            target_dir = Path(tmp) / "agent_env"
            target_dir.mkdir(parents=True, exist_ok=True)
            gemini_dest = target_dir / "GEMINI.md"
            gemini_dest.write_text(legacy_content, encoding="utf-8", newline="\n")

            # Dry-run should report [MERGE] and not modify file
            dry = subprocess.run(
                [sys.executable, str(installer), "--target", str(target_dir), "--dry-run"],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(dry.returncode, 0)
            self.assertIn("[MERGE]", dry.stdout)
            self.assertEqual(gemini_dest.read_text(encoding="utf-8"), legacy_content)

            # First install -> MERGE + create GEMINI.md.bak
            r1 = subprocess.run(
                [sys.executable, str(installer), "--target", str(target_dir)],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(r1.returncode, 0, r1.stderr)
            self.assertTrue((target_dir / "GEMINI.md.bak").is_file())
            self.assertEqual((target_dir / "GEMINI.md.bak").read_text(encoding="utf-8"), legacy_content)

            merged1 = gemini_dest.read_text(encoding="utf-8")
            self.assertIn("Keep mobile & Linux reverse-engineering rules untouched.", merged1)
            self.assertIn("Custom user workflow alpha-01.", merged1)
            self.assertEqual(merged1.count("<!-- BEGIN:ASTRIX-WINRE -->"), 1)
            self.assertEqual(merged1.count("<!-- END:ASTRIX-WINRE -->"), 1)

            # Second install -> UPDATE-BLOCK without duplicating block
            r2 = subprocess.run(
                [sys.executable, str(installer), "--target", str(target_dir)],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(r2.returncode, 0, r2.stderr)
            self.assertIn("[UPDATE-BLOCK]", r2.stdout)
            merged2 = gemini_dest.read_text(encoding="utf-8")
            self.assertEqual(merged2.count("<!-- BEGIN:ASTRIX-WINRE -->"), 1)
            self.assertEqual(merged2.count("<!-- END:ASTRIX-WINRE -->"), 1)
            self.assertIn("Custom user workflow alpha-01.", merged2)

            # Uninstall -> strips ASTRIX-WINRE block cleanly, preserving legacy content 100%
            ru = subprocess.run(
                [sys.executable, str(installer), "--target", str(target_dir), "--uninstall"],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(ru.returncode, 0, ru.stderr)
            after_un = gemini_dest.read_text(encoding="utf-8")
            self.assertNotIn("<!-- BEGIN:ASTRIX-WINRE -->", after_un)
            self.assertEqual(after_un.strip(), legacy_content.strip())

    def test_mcp_apps_connector_and_full_snippet_valid(self) -> None:
        sys.path.insert(0, str(PACK_ROOT / "tools"))
        import upstream_resolver

        apps_cfg_path = upstream_resolver.get_apps_config_path(PACK_ROOT)
        self.assertTrue(apps_cfg_path.is_file(), f"Missing apps config at {apps_cfg_path}")
        apps_json = json.loads(apps_cfg_path.read_text(encoding="utf-8"))
        self.assertEqual(
            apps_json["apps"]["ida_pro"]["exe_path"],
            r"C:\Program Files\IDA Professional 9.4\ida.exe",
        )
        self.assertGreaterEqual(len(apps_json["apps"]), 12)

        snippet = json.loads((PACK_ROOT / "templates" / "mcp-winre-snippet.json").read_text(encoding="utf-8"))
        servers = snippet["mcpServers"]
        for expected_srv in (
            "ida-mcp",
            "ida-pro-mcp",
            "idalib-mcp",
            "ghidra-mcp",
            "ghidra-mcp-extended",
            "x64dbg-mcp",
            "x32dbg-mcp",
            "binary-ninja-mcp",
            "ILSpy-Mcp",
            "dnspy-mcp",
            "windbg-mcp",
            "Frida-MCP",
            "radare2-mcp",
            "Reversecore_MCP",
            "angr-mcp",
            "rea",
        ):
            self.assertIn(expected_srv, servers, f"Missing {expected_srv} in mcp-winre-snippet.json")

        connector = PACK_ROOT / "tools" / "connect_mcp_apps.py"
        proc = subprocess.run(
            [sys.executable, str(connector), "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(report["total"], 12)
        self.assertEqual(report["portable_tools_present"], 11)

    def test_single_file_export_silent_mode_and_token_budget(self) -> None:
        cfg = json.loads((PACK_ROOT / "antigravity" / "config.json").read_text(encoding="utf-8"))
        tb = cfg["token_budget"]
        self.assertTrue(tb.get("single_file_export_only"))
        self.assertTrue(tb.get("skip_auto_report_on_export"))
        self.assertEqual(tb.get("chat_export_ack_max_lines"), 1)

        gemini_txt = (PACK_ROOT / "antigravity" / "GEMINI.md").read_text(encoding="utf-8")
        self.assertIn("1 file duy nhất", gemini_txt)
        rep_skill = (PACK_ROOT / "skills" / "astrix-win-technical-reporting" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("single_file_export_only=true", rep_skill)

        connector = PACK_ROOT / "tools" / "connect_mcp_apps.py"
        proc = subprocess.run(
            [sys.executable, str(connector), "--export-config"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        out_lines = [ln for ln in proc.stdout.strip().splitlines() if ln.strip()]
        self.assertEqual(len(out_lines), 1, f"Expected 1-line silent export ack, got: {out_lines}")
        self.assertTrue(out_lines[0].startswith("OK: "))

    def test_relocated_upstream_root_external_path_resolution(self) -> None:
        sys.path.insert(0, str(PACK_ROOT / "tools"))
        import connect_mcp_apps
        import upstream_resolver

        with tempfile.TemporaryDirectory() as ext_tmp:
            ext_up = Path(ext_tmp) / "D_drive_upstream"
            (ext_up / "mcp-servers" / "ida-mcp").mkdir(parents=True)
            (ext_up / "mcp-servers" / "GhidraMCP").mkdir(parents=True)
            (ext_up / "rea-ecosystem" / "rea" / "skills" / "reverse-engineer-anything").mkdir(parents=True)
            (ext_up / "rea-ecosystem" / "rea" / "skills" / "reverse-engineer-anything" / "SKILL.md").write_text(
                "---\nname: reverse-engineer-anything\n---\n", encoding="utf-8"
            )

            old_env = os.environ.get("ASTRIX_UPSTREAM_ROOT")
            old_tools_env = os.environ.get("ASTRIX_TOOLS_ROOT")
            ext_tools = Path(ext_tmp) / "D_drive_MCP_Server_Tool"
            (ext_tools / "apps" / "ghidra").mkdir(parents=True)
            (ext_tools / "apps" / "ghidra" / "ghidraRun.bat").write_text("@echo off\n", encoding="utf-8")
            (ext_tools / "servers" / "native" / "ILSpy-Mcp").mkdir(parents=True)
            (ext_tools / "servers" / "native" / "ILSpy-Mcp" / "ILSpy.Mcp.exe").write_bytes(b"MZ")

            os.environ["ASTRIX_UPSTREAM_ROOT"] = str(ext_up)
            os.environ["ASTRIX_TOOLS_ROOT"] = str(ext_tools)
            try:
                resolved = upstream_resolver.resolve_repo_path("upstream/mcp-servers/ida-mcp", PACK_ROOT)
                self.assertEqual(resolved, ext_up / "mcp-servers" / "ida-mcp")
                self.assertNotIn("upstream\\upstream", str(resolved))
                self.assertNotIn("upstream/upstream", resolved.as_posix())

                gh_expanded = upstream_resolver.expand_path_tokens("<tools_root>\\apps\\ghidra\\ghidraRun.bat", PACK_ROOT)
                self.assertEqual(Path(gh_expanded), ext_tools / "apps" / "ghidra" / "ghidraRun.bat")

                apps_data = json.loads(upstream_resolver.get_apps_config_path(PACK_ROOT).read_text(encoding="utf-8"))
                cfg = connect_mcp_apps.build_full_mcp_config(apps_data, PACK_ROOT)
                ida_args = cfg["mcpServers"]["ida-mcp"]["args"]
                self.assertIn(str(ext_up / "mcp-servers" / "ida-mcp"), ida_args)
                # Verify portable ILSpy.Mcp.exe inside relocated D:\MCP-Server-Tool\servers\native is picked automatically!
                self.assertEqual(
                    cfg["mcpServers"]["ILSpy-Mcp"]["command"],
                    str(ext_tools / "servers" / "native" / "ILSpy-Mcp" / "ILSpy.Mcp.exe"),
                )

                env = dict(os.environ)
                pr_doc = subprocess.run(
                    [sys.executable, str(PACK_ROOT / "tools/doctor.py")],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    env=env,
                )
                self.assertEqual(pr_doc.returncode, 0, pr_doc.stderr)
                self.assertIn(str(ext_up), pr_doc.stdout)

                pr_comp = subprocess.run(
                    [sys.executable, str(PACK_ROOT / "install_companion_skills.py")],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    env=env,
                )
                self.assertEqual(pr_comp.returncode, 0, pr_comp.stderr)
                self.assertIn("Discovered", pr_comp.stdout)
            finally:
                if old_env is None:
                    os.environ.pop("ASTRIX_UPSTREAM_ROOT", None)
                else:
                    os.environ["ASTRIX_UPSTREAM_ROOT"] = old_env
                if old_tools_env is None:
                    os.environ.pop("ASTRIX_TOOLS_ROOT", None)
                else:
                    os.environ["ASTRIX_TOOLS_ROOT"] = old_tools_env


if __name__ == "__main__":
    unittest.main()

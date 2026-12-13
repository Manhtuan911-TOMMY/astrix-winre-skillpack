#!/usr/bin/env python3
# tests/test_skills_frontmatter.py
"""Validate YAML frontmatter, <= 65 line budget, UTF-8 no BOM, and runnable Python-First RE scripts."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parent.parent


def parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}
    meta: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta


class TestSkillsFrontmatterAndScripts(unittest.TestCase):
    def test_all_skills_frontmatter_and_line_budget(self) -> None:
        manifest = json.loads((PACK_ROOT / "pack-manifest.json").read_text(encoding="utf-8"))
        expected_ver = manifest["version"]
        skills_dir = PACK_ROOT / "skills"

        skill_folders = sorted([d for d in skills_dir.iterdir() if d.is_dir()])
        self.assertGreaterEqual(len(skill_folders), 32)

        for folder in skill_folders:
            self.assertTrue(folder.name.startswith("astrix-win-"), f"Invalid prefix: {folder.name}")
            smd = folder / "SKILL.md"
            self.assertTrue(smd.is_file(), f"Missing {smd}")

            raw = smd.read_bytes()
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), f"BOM found in {smd}")
            text = raw.decode("utf-8")
            lines = text.splitlines()
            self.assertLessEqual(len(lines), 65, f"{smd} has {len(lines)} lines (limit 65)")

            meta = parse_frontmatter(text)
            for req_key in ("name", "version", "category", "description"):
                self.assertIn(req_key, meta, f"Missing frontmatter '{req_key}' in {smd}")
                self.assertTrue(meta[req_key], f"Empty frontmatter '{req_key}' in {smd}")

            self.assertEqual(meta["name"], folder.name)
            self.assertEqual(meta["version"], expected_ver)
            self.assertNotIn("TODO", text)

    def test_python_first_scripts_execute_and_respect_line_budget(self) -> None:
        target_pe = Path(sys.executable)
        if not target_pe.is_file():
            target_pe = Path(r"C:\Windows\System32\notepad.exe")

        pe_triage = PACK_ROOT / "skills" / "astrix-win-pe-triage" / "scripts" / "pe_triage.py"
        quick_scan = PACK_ROOT / "skills" / "astrix-win-python-re-offload" / "scripts" / "py_quick_scan.py"
        hash_lookup = PACK_ROOT / "skills" / "astrix-win-string-config-decoder" / "scripts" / "api_hash_lookup.py"

        for script in (pe_triage, quick_scan):
            proc = subprocess.run(
                [sys.executable, str(script), str(target_pe)],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(proc.returncode, 0, f"{script.name} failed: {proc.stderr}")
            out_lines = proc.stdout.strip().splitlines()
            self.assertLessEqual(len(out_lines), 40, f"{script.name} output exceeded 40 lines")
            parsed = json.loads(proc.stdout)
            self.assertIn("sha256", parsed)

        proc_hash = subprocess.run(
            [sys.executable, str(hash_lookup), "--api", "VirtualAlloc", "--dll", "kernel32.dll"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(proc_hash.returncode, 0)
        hdata = json.loads(proc_hash.stdout)
        self.assertEqual(hdata["hashes"]["ror13"], "0x91AFCA54")

        proc_resolve = subprocess.run(
            [sys.executable, str(hash_lookup), "--hash", "0x91AFCA54"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(proc_resolve.returncode, 0)
        rdata = json.loads(proc_resolve.stdout)
        self.assertGreaterEqual(rdata["match_count"], 1)


if __name__ == "__main__":
    unittest.main()

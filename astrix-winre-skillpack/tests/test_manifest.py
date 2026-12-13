#!/usr/bin/env python3
# tests/test_manifest.py
"""Verify 100% alignment between pack-manifest.json, skills/, upstream-sources.json, and GEMINI.md."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parent.parent

EXPECTED_GROUPS = {
    "rea-ecosystem": 3,
    "skills-packs": 6,
    "mcp-servers": 6,
    "token-saving": 8,
    "agent-discipline": 2,
    "dotnet-malware": 4,
    "win-debug-engines": 4,
    "python-re": 3,
}


class TestPackManifest(unittest.TestCase):
    def test_manifest_and_skills_directory_match_100_percent(self) -> None:
        manifest_path = PACK_ROOT / "pack-manifest.json"
        self.assertTrue(manifest_path.is_file(), "pack-manifest.json missing")
        raw = manifest_path.read_bytes()
        self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), "pack-manifest.json must be UTF-8 no BOM")

        manifest = json.loads(raw.decode("utf-8"))
        self.assertEqual(manifest["name"], "astrix-winre-skillpack")
        self.assertEqual(manifest["skill_prefix"], "astrix-win-")

        skills = manifest["skills"]
        self.assertGreaterEqual(len(skills), 32)
        self.assertEqual(manifest["skill_count"], len(skills))

        manifest_names = [s["name"] for s in skills]
        self.assertEqual(len(manifest_names), len(set(manifest_names)), "Duplicate skill names in manifest")

        skills_dir = PACK_ROOT / "skills"
        disk_dirs = sorted([d.name for d in skills_dir.iterdir() if d.is_dir()])
        self.assertEqual(
            sorted(manifest_names),
            disk_dirs,
            "Mismatch between pack-manifest.json skills and skills/ directories",
        )

        for s in skills:
            self.assertTrue(s["name"].startswith("astrix-win-"))
            skill_md = PACK_ROOT / s["path"]
            self.assertTrue(skill_md.is_file(), f"Missing SKILL.md for {s['name']}")
            for sc in s.get("scripts", []):
                self.assertTrue((PACK_ROOT / sc).is_file(), f"Missing script {sc}")

    def test_upstreams_36_repositories_and_lock(self) -> None:
        up_path = PACK_ROOT / "upstream-sources.json"
        lock_path = PACK_ROOT / "provenance" / "sources-lock.json"
        self.assertTrue(up_path.is_file())
        self.assertTrue(lock_path.is_file())

        up = json.loads(up_path.read_text(encoding="utf-8"))
        lock = json.loads(lock_path.read_text(encoding="utf-8"))

        repos = up["repositories"]
        self.assertEqual(len(repos), 36)
        self.assertEqual(up["total_repositories"], 36)

        counts: dict[str, int] = {}
        for r in repos:
            counts[r["group"]] = counts.get(r["group"], 0) + 1
            self.assertIn(r["repo"], lock["sources"], f"Missing {r['repo']} in sources-lock.json")

        self.assertEqual(counts, EXPECTED_GROUPS)

    def test_gemini_orchestrators_synced_and_within_budget(self) -> None:
        g1 = PACK_ROOT / "antigravity" / "GEMINI.md"
        g2 = PACK_ROOT / "antivity" / "GEMINI.md"
        self.assertTrue(g1.is_file())
        self.assertTrue(g2.is_file())

        t1 = g1.read_text(encoding="utf-8")
        t2 = g2.read_text(encoding="utf-8")
        self.assertEqual(t1, t2, "antigravity/GEMINI.md and antivity/GEMINI.md out of sync")
        self.assertLessEqual(len(t1.splitlines()), 160, "GEMINI.md exceeds 160-line runtime budget")


if __name__ == "__main__":
    unittest.main()

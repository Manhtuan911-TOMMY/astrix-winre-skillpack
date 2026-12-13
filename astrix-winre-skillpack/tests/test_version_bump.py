#!/usr/bin/env python3
# tests/test_version_bump.py
"""Test version bumping (1.1 -> 1.2 -> 1.3 -> 2.0), CHANGELOG prepending, and dry-run isolation."""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACK_ROOT / "tools"))

import update_pack  # noqa: E402
import verify_integrity  # noqa: E402


class TestVersionBumpAndChangelog(unittest.TestCase):
    def test_bump_version_math(self) -> None:
        self.assertEqual(update_pack.bump_version_str("1.1", "minor"), "1.2")
        self.assertEqual(update_pack.bump_version_str("1.2", "minor"), "1.3")
        self.assertEqual(update_pack.bump_version_str("1.3", "major"), "2.0")

    def test_end_to_end_bump_sequence_and_changelog_prepend(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp) / "pack"
            tmp_root.mkdir(parents=True, exist_ok=True)

            # Copy pack excluding heavy upstream/, MCP-Server-Tool/, and installed workspace dot-folders
            for item in PACK_ROOT.iterdir():
                if item.name in ("upstream", "MCP-Server-Tool", "MCP Server Tool", "__pycache__", ".git", ".agents", ".claude", ".cursor"):
                    continue
                dst = tmp_root / item.name
                if item.is_dir():
                    shutil.copytree(item, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
                else:
                    shutil.copy2(item, dst)

            # Normalize baseline to 1.1 in temp copy
            manifest_p = tmp_root / "pack-manifest.json"
            m_init = json.loads(manifest_p.read_text(encoding="utf-8"))
            m_init["version"] = "1.1"
            manifest_p.write_text(json.dumps(m_init, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            update_pack.sync_docs.sync_all(tmp_root, override_version="1.1")
            verify_integrity.write_checksums(tmp_root)

            # 1. Decision gate with no changes -> Already up to date (v1.1)
            rc0, info0 = update_pack.update_pack(
                root=tmp_root, skip_upstream=True, force=False, dry_run=False, run_tests=False
            )
            self.assertEqual(rc0, 0)
            self.assertEqual(info0["status"], "up_to_date")

            # 2. Dry-run forced bump -> must not mutate version 1.1 on disk
            rc_dry, info_dry = update_pack.update_pack(
                root=tmp_root, bump_mode="minor", note="Dry run test", skip_upstream=True, force=True, dry_run=True, run_tests=False
            )
            self.assertEqual(rc_dry, 0)
            self.assertEqual(info_dry["new_version"], "1.2")
            self.assertEqual(json.loads(manifest_p.read_text(encoding="utf-8"))["version"], "1.1")

            # 3. Real bumps: 1.1 -> 1.2 -> 1.3 -> 2.0
            for mode, expected_ver, note in (
                ("minor", "1.2", "Release 1.2 note"),
                ("minor", "1.3", "Release 1.3 note"),
                ("major", "2.0", "Major 2.0 note"),
            ):
                rc, info = update_pack.update_pack(
                    root=tmp_root,
                    bump_mode=mode,
                    note=note,
                    skip_upstream=True,
                    force=True,
                    dry_run=False,
                    run_tests=False,
                )
                self.assertEqual(rc, 0)
                self.assertEqual(info["new_version"], expected_ver)
                self.assertEqual(json.loads(manifest_p.read_text(encoding="utf-8"))["version"], expected_ver)
                ok_chk, issues, _ = verify_integrity.verify_checksums(tmp_root)
                self.assertTrue(ok_chk, f"Checksum mismatch after v{expected_ver}: {issues}")

            changelog_txt = (tmp_root / "CHANGELOG.md").read_text(encoding="utf-8")
            idx_20 = changelog_txt.index("## [2.0]")
            idx_13 = changelog_txt.index("## [1.3]")
            idx_12 = changelog_txt.index("## [1.2]")
            idx_11 = changelog_txt.index("## [1.1]")
            self.assertTrue(idx_20 < idx_13 < idx_12 < idx_11, "CHANGELOG versions not prepended in descending order")


if __name__ == "__main__":
    unittest.main()

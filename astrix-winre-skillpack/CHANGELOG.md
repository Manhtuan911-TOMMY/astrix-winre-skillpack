# CHANGELOG — `astrix-winre-skillpack`

Mọi thay đổi phiên bản, đồng bộ 36 repo upstream và cập nhật skill cục bộ đều được ghi tự động tại đây.

## [1.2] - 2026-12-11

### Notes
- v1.2: Safe-merge GEMINI.md, full 32-skill routing, ignore upstream indexing, PS5.1 update.ps1 fix, MCP snippet & real PE smoke-tests

### Upstream Updated
- None (upstream commit lock unchanged or `--skip-upstream`).

### Local Skills Changed
- None (forced release / metadata sync).

### Integrity
- Verified `93` tracked artifacts in `provenance/checksums.sha256`.

## [1.1] - 2026-12-11

### Notes
- Khởi tạo bản phát hành chuẩn `astrix-winre-skillpack` **v1.1** gồm **32 skills `astrix-win-*`** chuyên sâu dịch ngược & giải mã Windows PE (`.exe`, `.dll`, `.sys`, x86/x64, `.NET`, Go, Rust, PyInstaller, Electron, Unity IL2CPP).
- Tích hợp kiến trúc **Python-First Offloading** (`pe_triage.py`, `api_hash_lookup.py`, `py_quick_scan.py`, IDA `py_eval` batching, `Reversecore_MCP` tiered summary, `angr` symbolic solver) cắt giảm 80–94% token.
- Thiết lập cơ chế tự động đồng bộ 36 kho nguồn upstream, kiểm định SHA-256 (`provenance/checksums.sha256`) và tự động nâng phiên bản (`tools/update_pack.py`, `tools/update.ps1`, `tools/doctor.py`).

### Upstream Updated
- Khóa baseline **36/36** kho nguồn upstream thuộc 8 nhóm trong `upstream-sources.json` và `provenance/sources-lock.json`.

### Local Skills Changed
- Khởi tạo đồng bộ 32/32 thư mục `skills/astrix-win-*/SKILL.md` (≤ 65 dòng/skill) kèm `references/cheatsheet.md` và 3 script Python stdlib.

### Integrity
- Xác thực toàn vẹn SHA-256 trên toàn bộ skillpack thông qua `tools/verify_integrity.py`.

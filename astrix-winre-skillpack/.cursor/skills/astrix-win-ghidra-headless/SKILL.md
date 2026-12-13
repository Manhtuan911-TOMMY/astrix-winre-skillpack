---
name: astrix-win-ghidra-headless
version: "1.2"
category: native-re
description: "Tự động hóa dịch ngược không cần GUI bằng Ghidra Headless theo pha P0-P4, PyGhidra và GhidraMCP ghi artifact ra đĩa."
---

# `astrix-win-ghidra-headless`

## 1. Khi nào kích hoạt
- Môi trường không mở sẵn IDA GUI, cần chạy batch decompilation CLI hoặc dùng `GhidraMCP`/`ghidra-mcp`.
- Phân tích tự động nhiều file `.exe`/`.dll`/`.sys` xuất CFG, callgraph và pseudocode ra đĩa.

## 2. Quy trình cốt lõi
1. Tổ chức theo pipeline `headless-ghidra` P0–P4: `P0 Import/Auto-Analyze` → `P1 Triage Index` → `P2 CallGraph/Xrefs` → `P3 Targeted Decompile` → `P4 Verification Export`.
2. Chạy `analyzeHeadless <proj_dir> <proj_name> -import <bin> -postScript ExportSummary.py` đổ kết quả JSON/C ra thư mục `artifacts/`.
3. Dùng script Python cục bộ hoặc `context-mode` truy vấn trên file artifact trên đĩa, chỉ kéo đúng hàm mục tiêu vào ngữ cảnh.
4. Nếu kết nối `GhidraMCP`/`ghidra-mcp` trực tiếp: liệt kê functions theo filter/imports trước, đổi tên/kiểu dữ liệu rồi mới đọc decompile hàm đích.

## 3. Luật tiết kiệm token & Evidence
- Tắt các analyzer tốn thời gian không cần thiết (như PDB tải mạng khi offline) để tăng tốc `analyzeHeadless`.
- Không bao giờ xuất toàn bộ decompile của mọi hàm CRT/runtime tĩnh vào khung hội thoại.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `ByteLandTechnology/headless-ghidra`, `LaurieWired/GhidraMCP`, `bethington/ghidra-mcp`, `trailofbits/skills-curated`.
- Tham chiếu sâu: `skills/astrix-win-ghidra-headless/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).

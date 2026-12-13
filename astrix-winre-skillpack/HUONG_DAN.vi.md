# Hướng Dẫn Sử Dụng Nhanh — `astrix-winre-skillpack` v1.2

**Phiên bản hiện tại:** `v1.2` | **Quy mô:** `32 Skills (astrix-win-*)` + `36 Upstream Repos` | **Nền tảng:** `Windows 11`

---

## 1. Tổng quan & Tác dụng cốt lõi

`astrix-winre-skillpack` là bộ kỹ năng AI Agent chuyên sâu dịch ngược và giải mã tệp nhị phân Windows (`.exe`, `.dll`, `.sys`, `x86`/`x64`, `.NET`, `Go`, `Rust`, `PyInstaller`, `Electron`, `Unity IL2CPP`).

> [!IMPORTANT]
> **Cơ chế Python-First Offloading (Tiết kiệm 80–94% Token):**
> - **Quét tĩnh bằng Python cục bộ:** Chạy `pe_triage.py`, `py_quick_scan.py`, `api_hash_lookup.py` xuất **JSON gọn ≤ 40 dòng**, triệt tiêu thói quen đổ dump header/strings thô vào hội thoại.
> - **IDA Batch `py_eval` & Tiered MCP:** Gom hàng chục thao tác Xrefs/đổi tên/giải mã trong IDA vào **1 lượt `py_eval`**; chạy `Reversecore_MCP` ở chế độ `tiered` + `detail="summary"` (-94.4% token); ghi artifact `headless-ghidra` P0–P4 ra đĩa.
> - **Symbolic Offloading (`angr`) & Xuất File Duy Nhất (Zero Report Overhead):** Dùng `angr`/`angr_mcp` giải nhánh rối/MBA tự động; khi xuất file chỉ ghi **đúng 1 file duy nhất** (không tạo file báo cáo phụ, chat chỉ trả 1 dòng `OK: <path>`), chỉ viết báo cáo khi được yêu cầu tường minh.

---

## 2. Bản đồ Thư mục & Tác dụng từng File

| Đường dẫn | Tác dụng cốt lõi |
|---|---|
| `antigravity/GEMINI.md` | Bộ điều phối trung tâm (≤ 160 dòng): 5 luật tiết kiệm token, bảng định tuyến 32 skills & 4 luồng RE |
| `antigravity/config.json` | Cấu hình ngân sách token (`40` dòng JSON, `65` dòng SKILL) và profile MCP `tiered`/`compact` |
| `antivity/GEMINI.md` | Bản sao đồng bộ `GEMINI.md` tương thích hệ sinh thái Agent phụ |
| `skills/astrix-win-*/` | Trọn bộ **32 skills** (`SKILL.md` ≤ 65 dòng + `references/cheatsheet.md` + 3 script Python chạy thật) |
| `companion-skills/` | **21 skill tinh hoa** đã rút gọn từ upstream (`caveman`, `token-saviour`, `rea`, `idapython`, `headless-ghidra`, `yara`... chỉ ~1 MB; đã xóa `upstream/` tiết kiệm ~638 MB) |
| `tools/doctor.py` | Chẩn đoán 1 chạm: kiểm tra 32 skills đã cài, cấu hình 12 MCP servers, CLI tools và 6 thư viện Python RE |
| `tools/update_pack.py` | Đồng bộ 36 repo upstream, phát hiện skill đổi, tự tăng version (`1.1` → `1.2` → `2.0`) & ghi `CHANGELOG.md` |
| `tools/update.ps1` | Wrapper PowerShell 1 chạm tự dò Python chuẩn trên Windows và gọi `tools/update_pack.py` |
| `tools/build_skills.py` | Script sinh hàng loạt 32 skills và đồng bộ toàn bộ cấu trúc từ đặc tả chuẩn |
| `tools/sync_docs.py` | Đồng bộ version và bảng skill vào `pack-manifest.json`, `GEMINI.md`, `FULL-SKILLS-README.md` |
| `tools/verify_integrity.py` | Sinh (`--write`) và đối chiếu (`--check`) bảng mã băm `provenance/checksums.sha256` |
| `install.py` | Cài đặt 32 skills + Safe-Merge `GEMINI.md` vào Antigravity / `.agents` / `.claude` / `.cursor` |
| `MCP-Server-Tool/` | **Gói di động (`apps/` + `cli/` + `servers/native/` + `servers/python/`)** chứa 11 App RE & 18 MCP Server — cắt/dán sang `D:\MCP-Server-Tool` |
| `templates/mcp_apps_paths.json` | **File trung tâm duy nhất** trỏ `tools_root` (VD `D:\MCP-Server-Tool`), `upstream_root` (`D:\upstream`) & IDA Pro 9.4 |
| `tools/connect_mcp.ps1` | Script 1 chạm đổi ổ `D:\`, mở App RE thật, chờ bắt tay MCP và báo `[THÀNH CÔNG]` (gọi thẳng `.\connect_mcp.ps1` từ thư mục ngoài) |
| `tools/doctor.ps1` & `tools/install.ps1` | Wrapper PowerShell tự né lỗi Microsoft Store Python Alias (gọi thẳng `.\doctor.ps1`, `.\install.ps1` từ thư mục ngoài) |
| `tools/download_mcp_tools.py` | Công cụ tự động tải & build toàn bộ 11 App/MCP Server (Ghidra, x64dbg, dnSpy, ILSpy, WinDbg, Radare2...) vào `MCP-Server-Tool/` |
| `tools/upstream_resolver.py` | Bộ giải đường dẫn trung tâm giữ nguyên 100% kết nối khi dời `MCP-Server-Tool` hoặc `upstream` sang ổ đĩa khác |
| `templates/mcp-winre-snippet.json` | Trọn bộ **18 cấu hình MCP Servers** tự động cập nhật đường dẫn thật để ghép vào `mcp_config.json` |
| `install_companion_skills.py` | Cài thêm companion skills (`rea`, `caveman`, `token-saviour`) & in lệnh setup MCP/Python RE |
| `pack-manifest.json` | Manifest trung tâm quản lý phiên bản, danh mục 32 skills và 4 workflows chuẩn |
| `upstream-sources.json` | Danh mục 36 kho nguồn upstream chia theo 8 nhóm kỹ thuật kèm branch & commit |
| `provenance/` | Chứa `checksums.sha256` (toàn vẹn file) và `sources-lock.json` (khóa commit 36 repo upstream) |
| `reports/` | Mẫu báo cáo `report-template.md`, bộ nhớ phiên `case-AGENTS-template.md` và `last-update-report.md` |
| `evals/` & `tests/` | Bộ kịch bản kiểm định định tuyến/chống ảo giác (`evals/`) và Unit Tests tự động (`tests/`) |

---

## 3. Cài đặt nhanh trong 3 bước

```powershell
# Bước 1: Safe-Merge 32 skills astrix-win-* + 21 companion-skills + khối ASTRIX-WINRE vào IDE
.\install.ps1 -Target all
& "$env:LOCALAPPDATA\Python\bin\python.exe" astrix-winre-skillpack/install_companion_skills.py --target all

# Bước 2: Cài trọn bộ thư viện Python-First RE (dùng trực tiếp Python thật trên máy, tự né lỗi Microsoft Store Alias)
& "$env:LOCALAPPDATA\Python\bin\python.exe" -m pip install pefile lief capstone unicorn pycryptodome flare-capa angr

# Bước 3: Chạy Doctor kiểm tra toàn diện hệ thống (gỡ khối an toàn khi cần: .\install.ps1 -Target all -Uninstall)
.\doctor.ps1
```
> **Lưu ý Safe-Merge & MCP:** `install.py` bảo toàn 100% nội dung `GEMINI.md` cũ của `astrix-re-skillpack` (chỉ cập nhật trong cặp thẻ `ASTRIX-WINRE`, hỗ trợ `--dry-run` và `--uninstall`).
> Nếu chưa khai báo MCP Windows RE, mở ngay mẫu cấu hình sẵn tại `templates/mcp-winre-snippet.json` (`Reversecore_MCP` đã bật `tiered` + `compact`).
> Chạy `.\tools\update.ps1 -Note "..." -SkipUpstream -DryRun` (hoặc cờ `--note`) trên cả PowerShell 5.1 & 7+.

---

## 4. Cách kiểm tra AI đã nhận Skill & kết nối MCP chưa

- **Cách 1 (Dùng gói `MCP-Server-Tool` & `connect_mcp.ps1` nối App thật ngoài máy với AI):**
  - **IDA Pro 9.4** giữ nguyên tại `C:\Program Files\IDA Professional 9.4\ida.exe`; **toàn bộ 11 công cụ còn lại** (`Ghidra` + `GhidraMCP`, `x64dbg` + plugin `.dp64`, `dnSpyEx` + `DnSpyMcpServer.exe`, `ILSpy` + `ILSpy.Mcp.exe`, `WinDbgMCP.Server.exe`, `Radare2` + `r2mcp`, `Binary Ninja Free`, `Frida` + `frida-server`, `angr-mcp`, `Reversecore_MCP`, `rea` + `diec`/`capa`/`floss`/`rtk`) đều nằm gọn trong thư mục **`MCP-Server-Tool/`**.
  ```powershell
  # 1. Chỉ xuất duy nhất file templates/mcp-winre-snippet.json (1 dòng OK, không in báo cáo thừa; thêm -Status nếu muốn xem bảng 12 App)
  .\connect_mcp.ps1 -ExportConfig

  # 2. Mở App thật từ MCP-Server-Tool (hoặc IDA 9.4) và chờ tới khi nối được với AI thì báo [THÀNH CÔNG]:
  .\connect_mcp.ps1 -App ida    -Setup -Launch -Wait 120
  .\connect_mcp.ps1 -App ghidra -Launch -Wait 120
  .\connect_mcp.ps1 -App x64dbg -Launch -Wait 120
  .\connect_mcp.ps1 -App dnspy  -Launch

  # 3. Test bắt tay JSON-RPC 2.0 thật với các MCP Server đã build sẵn & tự ghép vào Antigravity:
  .\connect_mcp.ps1 -App ilspy  -Handshake
  .\connect_mcp.ps1 -App dnspy  -Handshake
  .\connect_mcp.ps1 -MergeTo "$env:USERPROFILE\.gemini\antigravity\mcp_config.json"
  .\doctor.ps1
  ```

> [!TIP]
> **Cách chuyển thư mục `MCP-Server-Tool` (và `upstream`) sang ổ `D:\` mà vẫn kết nối 100%:**
> 1. Cắt/di chuyển (Cut & Paste) thư mục **`MCP-Server-Tool`** sang ổ D (thành `D:\MCP-Server-Tool`). *(Tùy chọn: có thể chuyển luôn `upstream` sang `D:\upstream`)*.
> 2. Chạy **1 lệnh duy nhất** dưới đây *(hoặc mở `templates/mcp_apps_paths.json` sửa dòng `"tools_root": "D:\\MCP-Server-Tool"`)*:
>    ```powershell
>    # Nếu chỉ chuyển MCP-Server-Tool sang ổ D:
>    .\connect_mcp.ps1 -SetToolsRoot "D:\MCP-Server-Tool"
>
>    # Nếu chuyển cả MCP-Server-Tool và upstream sang ổ D:
>    .\connect_mcp.ps1 -SetToolsRoot "D:\MCP-Server-Tool" -SetUpstream "D:\upstream"
>
>    # Nếu đã ghép vào mcp_config.json của IDE trước đó, chạy thêm dòng này để IDE cập nhật đường dẫn ổ D mới:
>    .\connect_mcp.ps1 -MergeTo "$env:USERPROFILE\.gemini\antigravity\mcp_config.json"
>    ```
> Mọi đường dẫn `<tools_root>\...` của cả 11 công cụ, `doctor.py`, `templates/mcp-winre-snippet.json` và các file `.exe` MCP Server đều tự động nối thẳng sang `D:\MCP-Server-Tool` ngay lập tức!

- **Cách 2 (Hỏi thẳng AI trong Antigravity IDE bằng 2 câu prompt siêu ngắn):**
  1. *Kiểm tra nhận Orchestrator & 32 Skills:*
     > `Đọc antigravity/GEMINI.md, xác nhận số lượng skill astrix-win-* hiện có và nêu 5 quy tắc tiết kiệm token cốt lõi trong 6 dòng.`
  2. *Kiểm tra gọi MCP thực tế + Python-First Triage:*
     > `Dùng astrix-win-pe-triage chạy pe_triage.py trên C:\Windows\System32\notepad.exe và gọi thử 1 tool MCP hiện có (rea / ida-pro-mcp / Reversecore_MCP / ILSpy-Mcp / x64dbg) để xác nhận kết nối thật.`

---

## 5. Cách dùng hằng ngày theo 5 tình huống

| Tình huống thực tế | Luồng Skill tự động kích hoạt | Câu lệnh Prompt mẫu 1 dòng (Copy-Paste) |
|---|---|---|
| **1. Native `.exe`/`.dll` (Python-First + IDA `py_eval`)** | `pe-triage` → `python-re-offload` → `ida-pro-mcp` | `Triage sample.exe bằng pe_triage.py + py_quick_scan.py, sau đó dùng py_eval trong IDA gom Xrefs các API mạng/crypto và tóm tắt bảng hàm chính.` |
| **2. Ứng dụng `.NET` / C# (`ILSpy-Mcp` / `dnspy-mcp`)** | `pe-triage` → `dotnet-clr-re` → `string-config-decoder` | `Phân tích tệp app_dotnet.exe theo astrix-win-dotnet-clr-re, liệt kê EntryPoint/.cctor/P-Invoke qua ILSpy-Mcp và trích cấu hình ẩn bằng Python.` |
| **3. File bị Pack / Mã hóa chuỗi & API Hash** | `packer-unpacking` → `cpu-emulation` → `string-config-decoder` | `Kiểm tra packer của packed.bin, giả lập/unpack tìm OEP, tra API hash bằng api_hash_lookup.py và viết script Python giải mã toàn bộ chuỗi.` |
| **4. Hàm Check Key rối / CFF / MBA (`angr`)** | `deobfuscation-controlflow` → `symbolic-angr` → `verification-before-completion` | `Dùng astrix-win-symbolic-angr viết solver angr (auto_load_libs=False) giải điều kiện nhánh tại hàm 0x140001500 của crackme.exe và chạy kiểm chứng.` |
| **5. Phân tích Mã độc tĩnh & Viết YARA/Sigma** | `malware-forensics` → `crypto-protocol-re` → `yara-sigma-rules` | `Phân tích tĩnh mẫu suspect.bin (Static-First, không chạy file), bóc tách cấu hình C2, defang toàn bộ IOC và xuất báo cáo kèm luật YARA/Sigma.` |

---

## 6. Cách Update lên bản `1.2`, `1.3`, `2.0`

> [!TIP]
> Nếu không có commit mới từ 36 repo upstream và bạn chưa sửa skill cục bộ, lệnh update sẽ báo `Already up to date (v1.2)`. Thêm `--force` khi muốn chủ động đóng gói bản phát hành mới.

```powershell
# Cách 1: Chạy 1 chạm qua PowerShell (kéo commit mới từ 36 repo GitHub + tự tăng 1.2 -> 1.3 + ghi CHANGELOG.md)
.\update.ps1 -Note "Dong bo upstream moi nhat"

# Cách 2: Xem trước không ghi đĩa với -DryRun, hoặc chỉ bump nội bộ với -SkipUpstream
.\update.ps1 -SkipUpstream -Force -DryRun -Note "Xem truoc ban 1.3"
.\update.ps1 -SkipUpstream -Note "Cap nhat quy trinh unpack va IDA batch"

# Nâng phiên bản lớn (Major release: ví dụ 1.2 -> 2.0)
.\update.ps1 -Bump major -Force -Note "Phat hanh Major v2.0"
```

---

## 7. Cách tự thêm Skill mới `astrix-win-<ten>` (3 bước)

1. **Tạo thư mục & `SKILL.md` (≤ 65 dòng):** Tạo `skills/astrix-win-<ten>/SKILL.md` có YAML frontmatter (`name: astrix-win-<ten>`, `version: "1.2"`, `category`, `description`).
2. **Tự động đăng ký, nâng version & kiểm thử:**
   ```powershell
   .\update.ps1 -SkipUpstream -Note "Them skill astrix-win-<ten>"
   ```
3. **Đồng bộ sang IDE / Agent:**
   ```powershell
   .\install.ps1 -Target all
   ```

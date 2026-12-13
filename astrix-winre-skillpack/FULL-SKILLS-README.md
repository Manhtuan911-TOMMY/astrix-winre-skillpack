# FULL SKILLS README — `astrix-winre-skillpack` v1.2

Tài liệu tra cứu toàn diện **32 skills `astrix-win-*`**, cơ chế **Python-First Offloading** (cắt giảm 80–94% token), **4 luồng phối hợp chuẩn** và **36 kho nguồn upstream**.

## 1. Kiến trúc Python-First Offloading & 4 Tầng Tiết Kiệm Token

| Cơ chế | Công cụ / Script thực thi | Mức giảm Token | Quy tắc bắt buộc |
|---|---|:---:|---|
| **Local Python Triage** | `pe_triage.py`, `py_quick_scan.py`, `api_hash_lookup.py` | 85–92% | Xuất JSON gọn ≤ 40 dòng thay cho dump header/strings thô |
| **IDA Batch `py_eval`** | `ida-pro-mcp` + IDAPython batching | 80–90% | Gom Xrefs, rename, string decrypt vào 1 lượt `py_eval` |
| **Tiered MCP Profile** | `Reversecore_MCP` (`tiered` + `compact` + `summary`) | ~94.4% | Luôn truy vấn `detail="summary"` trước khi lấy chi tiết |
| **Headless Disk Slicing** | `headless-ghidra` (P0–P4) + `context-mode` (FTS5) | 85–99% | Đổ CFG/decompile/CAPA/FLOSS ra đĩa, chỉ đọc lát cắt khớp truy vấn |
| **Symbolic Solver** | `angr` / `angr_mcp` | 80–95% | Giải điều kiện nhánh rối/MBA bằng solver thay vì đọc ASM thủ công |
| **Single-File Silent Export** | `astrix-win-technical-reporting` + `astrix-win-token-saviour` | 90–98% | Khi xuất file chỉ ghi đúng **1 file duy nhất**, không tạo báo cáo phụ; chat chỉ trả 1 dòng `OK: <path>` |

## 2. Danh mục Đầy đủ 32 Skills (`astrix-win-*`)

| # | Tên Skill | Nhóm | Script đi kèm | Mô tả & Phạm vi kỹ thuật | Nguồn Upstream |
|:-:|---|---|---|---|---|
| 1 | `astrix-win-skill-router` | `orchestration` | — | Bộ định tuyến trung tâm phân loại tệp nhị phân Windows (.exe/.dll/.sys), xác định runtime/packer và ghép luồng skill tối ưu. | `morluto/rea`, `zhaoxuya520/reverse-skill`, `EncidXVII/claude-reverse-engineering-skill` |
| 2 | `astrix-win-token-saviour` | `context-efficiency` | — | Điều phối 4 tầng tiết kiệm token cho tác vụ RE Windows kết hợp context-mode, serena, rtk, caveman, ponytail, agy-fast và Python offloading. | `vagkaratzas/token-saviour`, `mksglu/context-mode`, `rtk-ai/rtk`, `oraios/serena`, `INK-Q/agy-fast` |
| 3 | `astrix-win-token-optimization` | `context-efficiency` | — | Nén ghi chú phiên dịch ngược, JSON tool output và báo cáo kỹ thuật theo phong cách mật độ cao caveman/headroom. | `JuliusBrussee/caveman`, `headroomlabs-ai/headroom`, `DietrichGebert/ponytail` |
| 4 | `astrix-win-progressive-disclosure` | `context-efficiency` | — | Chia nhỏ chiến dịch dịch ngược binary lớn (>5MB, multi-DLL, multi-stage loader) thành các chặng độc lập lưu trạng thái vào AGENTS.md. | `EncidXVII/claude-reverse-engineering-skill`, `guelfoweb/malware-analysis-static`, `anthropics/skills` |
| 5 | `astrix-win-pe-triage` | `pe-triage` | `pe_triage.py` | Phân tích cấu trúc PE32/PE32+ chuyên sâu bằng scripts/pe_triage.py và Detect It Easy (diec) trước khi mở disassembler. | `EncidXVII/claude-reverse-engineering-skill`, `juank115/reverse-engineerskill`, `guelfoweb/malware-analysis-static` |
| 6 | `astrix-win-x86-x64-abi` | `windows-internals` | — | Chuẩn hóa đọc hợp ngữ x86/x64 Windows ABI, shadow space, UNWIND_INFO, cấu trúc TEB/PEB, SEH/VEH và syscall NTAPI. | `EncidXVII/claude-reverse-engineering-skill`, `JoasASantos/REA-Prompts`, `HexRaysSA/ida-mcp` |
| 7 | `astrix-win-dll-com-internals` | `windows-internals` | — | Dịch ngược chuyên sâu thư viện .dll, DllMain, DLL Proxying/Forwarding, C++ RTTI/vtable, đối tượng COM và giao diện RPC. | `guelfoweb/malware-analysis-static`, `JoasASantos/REA-Prompts`, `mrexodia/ida-pro-mcp` |
| 8 | `astrix-win-driver-sys-analysis` | `windows-internals` | — | Phân tích tĩnh và kiểm toán Windows Kernel Driver (.sys): DriverEntry, IRP dispatch, giải mã IOCTL, WDM/KMDF/Minifilter và WinDbg. | `guelfoweb/malware-analysis-static`, `zhaoxuya520/reverse-skill`, `memoryforensics1/windbg-mcp` |
| 9 | `astrix-win-packer-unpacking` | `deobfuscation` | — | Bóc tách lớp đóng gói/crypter (UPX, ASPack, NSIS/Inno/SFX, custom stub), xác định OEP, dump memory image sạch và tái tạo IAT. | `duty1g/x64dbg-mcp-server`, `guelfoweb/malware-analysis-static`, `zhaoxuya520/reverse-skill` |
| 10 | `astrix-win-deobfuscation-controlflow` | `deobfuscation` | — | Gỡ rối Control Flow Flattening (CFF), Opaque Predicates, Dead Code, Indirect Jumps và biểu thức MBA trong binary Windows. | `mrexodia/ida-pro-mcp`, `zhaoxuya520/reverse-skill`, `sandbornm/angr_mcp` |
| 11 | `astrix-win-string-config-decoder` | `decoding` | `api_hash_lookup.py` | Giải mã từ gốc chuỗi ẩn, stack strings, cấu hình tĩnh và Dynamic API Hashing bằng FLOSS, api_hash_lookup.py và script Python độc lập. | `guelfoweb/malware-analysis-static`, `JoasASantos/REA-Prompts`, `mrexodia/ida-pro-mcp` |
| 12 | `astrix-win-crypto-protocol-re` | `decoding` | — | Nhận diện và tái tạo thuật toán mật mã, Windows CNG/CryptoAPI, luồng nén và giao thức nhị phân tùy chỉnh. | `JoasASantos/REA-Prompts`, `trailofbits/skills`, `sjkim1127/Reversecore_MCP` |
| 13 | `astrix-win-vm-virtualized-analysis` | `deobfuscation` | — | Chiến lược phân tích binary có vùng mã ảo hóa (custom bytecode VM hoặc commercial protector như VMProtect/Themida). | `zhaoxuya520/reverse-skill`, `mrexodia/ida-pro-mcp`, `Akhil-Chaturvedi/Frida-MCP` |
| 14 | `astrix-win-ida-pro-mcp` | `native-re` | — | Vận hành IDA Pro, Hex-Rays Decompiler và ida-pro-mcp với kỷ luật py_eval IDAPython batching để tiết kiệm 80-90% token. | `HexRaysSA/ida-mcp`, `mrexodia/ida-pro-mcp`, `fosdickio/binary_ninja_mcp` |
| 15 | `astrix-win-ghidra-headless` | `native-re` | — | Tự động hóa dịch ngược không cần GUI bằng Ghidra Headless theo pha P0-P4, PyGhidra và GhidraMCP ghi artifact ra đĩa. | `ByteLandTechnology/headless-ghidra`, `LaurieWired/GhidraMCP`, `bethington/ghidra-mcp`, `trailofbits/skills-curated` |
| 16 | `astrix-win-binary-diffing` | `native-re` | — | So sánh đối chiếu hai phiên bản tệp nhị phân Windows (.exe/.dll/.sys) để tìm bản vá bảo mật, tính năng mới hoặc biến thể mã độc. | `bethington/ghidra-mcp`, `trailofbits/skills`, `morluto/rea` |
| 17 | `astrix-win-dotnet-clr-re` | `runtime-re` | — | Dịch ngược toàn diện ứng dụng .NET CLR, C#/VB.NET, gỡ làm rối assembly, phân tích P/Invoke và ReadyToRun/NativeAOT. | `bivex/ILSpy-Mcp`, `soufianetahiri/dnspy-mcp`, `guelfoweb/malware-analysis-static`, `morluto/rea` |
| 18 | `astrix-win-go-rust-re` | `runtime-re` | — | Dịch ngược tệp nhị phân Windows biên dịch từ Go (pclntab, Go register ABI) và Rust (demangling, monomorphized types, tokio). | `EncidXVII/claude-reverse-engineering-skill`, `morluto/rea`, `sjkim1127/Reversecore_MCP` |
| 19 | `astrix-win-python-electron-re` | `runtime-re` | — | Bóc tách từ gốc ứng dụng đóng gói Windows: PyInstaller, cx_Freeze, Nuitka, Electron (app.asar) và V8 bytecode (bytenode). | `morluto/rea`, `EncidXVII/claude-reverse-engineering-skill` |
| 20 | `astrix-win-unity-il2cpp-win` | `runtime-re` | — | Dịch ngược ứng dụng và game Unity trên Windows (Mono & IL2CPP): kết hợp GameAssembly.dll với global-metadata.dat. | `zhaoxuya520/reverse-skill`, `mrexodia/ida-pro-mcp`, `sjkim1127/Reversecore_MCP`, `morluto/rea` |
| 21 | `astrix-win-x64dbg-debugging` | `dynamic-analysis` | — | Gỡ lỗi động có kiểm soát trong VM Windows cô lập bằng x64dbg-mcp và windbg-mcp để bắt khóa runtime, OEP và vùng nhớ giải mã. | `duty1g/x64dbg-mcp-server`, `Wasdubya/x64dbgMCP`, `memoryforensics1/windbg-mcp` |
| 22 | `astrix-win-frida-win-trace` | `dynamic-analysis` | — | Quan sát hành vi runtime và bắt dữ liệu rõ trước mã hóa/sau giải mã trong VM Windows bằng Frida và Frida-MCP. | `Akhil-Chaturvedi/Frida-MCP`, `juank115/reverse-engineerskill`, `zhaoxuya520/reverse-skill` |
| 23 | `astrix-win-cpu-emulation` | `dynamic-analysis` | — | Giả lập cục bộ và an toàn từng hàm giải mã, shellcode hoặc unpacker stub Windows bằng Unicorn Engine, Qiling hoặc Speakeasy. | `guelfoweb/malware-analysis-static`, `morluto/awesome-reverse-engineering`, `sjkim1127/Reversecore_MCP` |
| 24 | `astrix-win-sysinternals-procmon` | `dynamic-analysis` | — | Lập hồ sơ hành vi cấp hệ điều hành trong VM Windows cô lập bằng bộ công cụ Sysinternals (ProcMon, Autoruns, TCPView). | `juank115/reverse-engineerskill`, `mrphrazer/agentic-malware-analysis` |
| 25 | `astrix-win-malware-forensics` | `malware-forensics` | — | Điều tra phòng thủ mã độc Windows: ánh xạ MITRE ATT&CK bằng CAPA, giải trích cấu hình C2 và chuẩn hóa danh sách IOCs đã defang. | `mrphrazer/agentic-malware-analysis`, `mandiant/capa`, `guelfoweb/malware-analysis-static`, `trailofbits/skills` |
| 26 | `astrix-win-yara-sigma-rules` | `malware-forensics` | — | Thiết kế luật phát hiện phòng thủ chất lượng cao cho Windows: luật YARA bền vững theo opcode/cấu trúc và luật Sigma/Sysmon. | `trailofbits/skills`, `guelfoweb/malware-analysis-static`, `mandiant/capa` |
| 27 | `astrix-win-evidence-review` | `verification-and-quality` | — | Thẩm định độc lập chuỗi bằng chứng dịch ngược từ SHA-256 mẫu gốc tới địa chỉ RVA/VA, output công cụ và kết luận kỹ thuật. | `morluto/rea`, `trailofbits/skills`, `obra/superpowers` |
| 28 | `astrix-win-verification-methodology` | `verification-and-quality` | — | Kiểm chứng hằng số bitmask, chữ ký Win32/NTAPI, mã lỗi NTSTATUS, IOCTL và offset struct theo nguồn Tier-1 thay vì trí nhớ LLM. | `trailofbits/skills`, `EncidXVII/claude-reverse-engineering-skill` |
| 29 | `astrix-win-verification-before-completion` | `verification-and-quality` | — | Thực thi quy tắc sắt Bằng chứng trước - Kết luận sau: chạy thực tế mọi script giải mã/kiểm thử và kiểm tra exit code trước khi báo hoàn thành. | `obra/superpowers`, `morluto/rea`, `trailofbits/skills` |
| 30 | `astrix-win-technical-reporting` | `reporting` | — | Xuất duy nhất 1 file kết quả không sinh báo cáo thừa; chỉ xuất báo cáo gọn 1 file khi được yêu cầu tường minh, kết hợp chống ngốn token. | `guelfoweb/malware-analysis-static`, `juank115/reverse-engineerskill`, `morluto/rea`, `JuliusBrussee/caveman`, `DietrichGebert/ponytail` |
| 31 | `astrix-win-python-re-offload` | `python-re` | `py_quick_scan.py` | Giảm 80-94% token bằng cách đẩy quét tĩnh, nhận diện hằng số mật mã, tháo lắp cục bộ và giải mã hàng loạt sang Python và Reversecore_MCP. | `sjkim1127/Reversecore_MCP`, `DietrichGebert/ponytail`, `mksglu/context-mode` |
| 32 | `astrix-win-symbolic-angr` | `python-re` | — | Thực thi ký hiệu (Symbolic Execution) và giải ràng buộc Z3/angr qua script Python hoặc angr_mcp để giải điều kiện nhánh phức tạp. | `sandbornm/angr_mcp`, `sjkim1127/Reversecore_MCP`, `zhaoxuya520/reverse-skill` |

## 3. Chi tiết 4 Luồng Phối Hợp Liên Skill (Workflows)

### Workflow-A: Native PE (x86/x64) bị Pack / Làm rối & Giải mã từ gốc
- **Mục tiêu:** Triage tĩnh nhanh bằng Python, bóc lớp packer/CFF, giải mã chuỗi/API hash bằng batch IDAPython + angr và kiểm chứng tái lập.
- **Chuỗi kích hoạt:** `astrix-win-skill-router` → `astrix-win-pe-triage` → `astrix-win-python-re-offload` → `astrix-win-packer-unpacking` → `astrix-win-cpu-emulation` → `astrix-win-deobfuscation-controlflow` → `astrix-win-symbolic-angr` → `astrix-win-ida-pro-mcp` → `astrix-win-string-config-decoder` → `astrix-win-verification-before-completion` → `astrix-win-technical-reporting`

### Workflow-B: Ứng dụng Đa Runtime (.NET / Go / Rust / Python / Electron / Unity)
- **Mục tiêu:** Nhận diện chính xác runtime từ PE header/metadata, dùng công cụ chuyên biệt từng runtime để khôi phục mã nguồn/type và giải mã giao thức.
- **Chuỗi kích hoạt:** `astrix-win-pe-triage` → `astrix-win-dotnet-clr-re` → `astrix-win-go-rust-re` → `astrix-win-python-electron-re` → `astrix-win-unity-il2cpp-win` → `astrix-win-crypto-protocol-re` → `astrix-win-verification-before-completion` → `astrix-win-technical-reporting`

### Workflow-C: DLL, COM, Kernel Driver (.sys) & So sánh Phiên bản
- **Mục tiêu:** Phân tích giao diện Export/COM/RPC/IOCTL, đối chiếu tài liệu Tier-1 Microsoft và so sánh bản vá bằng Binary Diffing.
- **Chuỗi kích hoạt:** `astrix-win-pe-triage` → `astrix-win-dll-com-internals` → `astrix-win-driver-sys-analysis` → `astrix-win-verification-methodology` → `astrix-win-binary-diffing` → `astrix-win-evidence-review` → `astrix-win-technical-reporting`

### Workflow-D: Điều tra Mã độc Windows & Detection Engineering
- **Mục tiêu:** Kết hợp CAPA/FLOSS/Python-Offload, giả lập hoặc quan sát trong VM cô lập, giải trích C2/IOCs defanged và viết luật YARA/Sigma.
- **Chuỗi kích hoạt:** `astrix-win-pe-triage` → `astrix-win-malware-forensics` → `astrix-win-python-re-offload` → `astrix-win-string-config-decoder` → `astrix-win-cpu-emulation` → `astrix-win-sysinternals-procmon` → `astrix-win-frida-win-trace` → `astrix-win-yara-sigma-rules` → `astrix-win-evidence-review` → `astrix-win-technical-reporting`

## 4. Liên kết 36 Kho Nguồn Upstream (8 Nhóm)

| # | Nhóm | Repo | Nhánh | Commit | Đường dẫn cục bộ | Vai trò |
|:-:|---|---|:---:|:---:|---|---|
| 1 | `rea-ecosystem` | [morluto/rea](https://github.com/morluto/rea.git) | `main` | `a630688` | `upstream/rea-ecosystem/rea` | Engine & MCP dieu phoi RE da nen tang theo chuan bang chung (Native/.NET/Electron) |
| 2 | `rea-ecosystem` | [JoasASantos/REA-Prompts](https://github.com/JoasASantos/REA-Prompts.git) | `main` | `9756618` | `upstream/rea-ecosystem/REA-Prompts` | Bo prompt chuyen sau phan tich binary native, crypto va giao thuc nhi phan |
| 3 | `rea-ecosystem` | [morluto/awesome-reverse-engineering](https://github.com/morluto/awesome-reverse-engineering.git) | `main` | `785ac4d` | `upstream/rea-ecosystem/awesome-reverse-engineering` | Danh muc cong cu, emulator va case study dich nguoc bang AI |
| 4 | `skills-packs` | [zhaoxuya520/reverse-skill](https://github.com/zhaoxuya520/reverse-skill.git) | `main` | `b972ad0` | `upstream/skills-packs/reverse-skill` | Bo dinh tuyen MASTER-ROUTING phan loai PE, packer, VM va Unity IL2CPP |
| 5 | `skills-packs` | [EncidXVII/claude-reverse-engineering-skill](https://github.com/EncidXVII/claude-reverse-engineering-skill.git) | `main` | `c80130d` | `upstream/skills-packs/claude-reverse-engineering-skill` | Triage PE/CLR, 14 playbook Progressive Disclosure va chong Prompt Injection |
| 6 | `skills-packs` | [trailofbits/skills](https://github.com/trailofbits/skills.git) | `main` | `c8b8821` | `upstream/skills-packs/trailofbits-skills` | Audit context, YARA authoring, binary diffing va kiem chung ky thuat |
| 7 | `skills-packs` | [trailofbits/skills-curated](https://github.com/trailofbits/skills-curated.git) | `main` | `6d05be4` | `upstream/skills-packs/trailofbits-skills-curated` | Skill curated cho Ghidra Headless va phan tich tinh tu dong |
| 8 | `skills-packs` | [juank115/reverse-engineerskill](https://github.com/juank115/reverse-engineerskill.git) | `main` | `b5223e4` | `upstream/skills-packs/reverse-engineerskill` | Pipeline RE 6 pha tu triage tinh toi IOC, Sysinternals va MITRE ATT&CK |
| 9 | `skills-packs` | [guelfoweb/malware-analysis-static](https://github.com/guelfoweb/malware-analysis-static.git) | `main` | `6eba45b` | `upstream/skills-packs/malware-analysis-static` | Phan tich tinh Windows PE/DLL/SYS/.NET, luu trang thai AGENTS.md & REPORT.md |
| 10 | `mcp-servers` | [HexRaysSA/ida-mcp](https://github.com/HexRaysSA/ida-mcp.git) | `main` | `70c62ef` | `upstream/mcp-servers/ida-mcp` | MCP chinh chu Hex-Rays truy van symbol, prototype, Xrefs va pseudocode |
| 11 | `mcp-servers` | [mrexodia/ida-pro-mcp](https://github.com/mrexodia/ida-pro-mcp.git) | `main` | `127f4da` | `upstream/mcp-servers/ida-pro-mcp` | MCP IDA Pro ho tro py_eval IDAPython batching, idalib-mcp va struct sync |
| 12 | `mcp-servers` | [LaurieWired/GhidraMCP](https://github.com/LaurieWired/GhidraMCP.git) | `main` | `1e98025` | `upstream/mcp-servers/GhidraMCP` | Bridge MCP ket noi Ghidra GUI decompile, doi ten ham va liet ke Xrefs |
| 13 | `mcp-servers` | [bethington/ghidra-mcp](https://github.com/bethington/ghidra-mcp.git) | `dev` | `186afbc` | `upstream/mcp-servers/ghidra-mcp` | Ghidra MCP mo rong 200+ tools, CFG export va binary diffing |
| 14 | `mcp-servers` | [duty1g/x64dbg-mcp-server](https://github.com/duty1g/x64dbg-mcp-server.git) | `main` | `cdca5f0` | `upstream/mcp-servers/x64dbg-mcp-server` | MCP x64dbg viet bang Zig ho tro DetectOEP, DumpModule va hardware BP |
| 15 | `mcp-servers` | [Wasdubya/x64dbgMCP](https://github.com/Wasdubya/x64dbgMCP.git) | `main` | `e7474e5` | `upstream/mcp-servers/x64dbgMCP` | Plugin MCP dieu khien stepping, memory dump va thanh ghi x64dbg/x32dbg |
| 16 | `token-saving` | [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman.git) | `main` | `c5fea1e` | `upstream/token-saving/caveman` | Nen van phong dau ra mat do cao (-65% token) giu nguyen 100% du lieu ky thuat |
| 17 | `token-saving` | [rtk-ai/rtk](https://github.com/rtk-ai/rtk.git) | `develop` | `771733e` | `upstream/token-saving/rtk` | Rust Token Killer nen stdout CLI/shell (-60% den -90% token) |
| 18 | `token-saving` | [mksglu/context-mode](https://github.com/mksglu/context-mode.git) | `main` | `46924fa` | `upstream/token-saving/context-mode` | MCP sandbox + SQLite FTS5 giu dump lon ngoai cua so ngu canh (-99%) |
| 19 | `token-saving` | [headroomlabs-ai/headroom](https://github.com/headroomlabs-ai/headroom.git) | `main` | `b3efcc9` | `upstream/token-saving/headroom` | Nen JSON, log va tool response lon (-60% den -95% token) |
| 20 | `token-saving` | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail.git) | `main` | `14f133a` | `upstream/token-saving/ponytail` | Quy tac sinh ma/script Python toi gian (-45% output token) |
| 21 | `token-saving` | [oraios/serena](https://github.com/oraios/serena.git) | `main` | `1ec1a71` | `upstream/token-saving/serena` | Truy van ma nguon theo symbol LSP thay vi doc toan bo tep (-66%) |
| 22 | `token-saving` | [vagkaratzas/token-saviour](https://github.com/vagkaratzas/token-saviour.git) | `main` | `8fe77b7` | `upstream/token-saving/token-saviour` | Bo dinh tuyen 4 tang tiet kiem token: serena -> rtk -> caveman -> ponytail |
| 23 | `token-saving` | [INK-Q/agy-fast](https://github.com/INK-Q/agy-fast.git) | `main` | `190a352` | `upstream/token-saving/agy-fast` | Toi uu luot goi tool song song cho Antigravity (-34% turns) |
| 24 | `agent-discipline` | [obra/superpowers](https://github.com/obra/superpowers.git) | `main` | `22f0b46` | `upstream/agent-discipline/superpowers` | Ky luat verification-before-completion bat buoc chay lenh va doc exit code |
| 25 | `agent-discipline` | [anthropics/skills](https://github.com/anthropics/skills.git) | `main` | `c82f95b` | `upstream/agent-discipline/anthropic-skills` | Chuan thiet ke SKILL.md gon nhe va progressive disclosure |
| 26 | `dotnet-malware` | [bivex/ILSpy-Mcp](https://github.com/bivex/ILSpy-Mcp.git) | `main` | `58b01c1` | `upstream/dotnet-malware/ILSpy-Mcp` | MCP ICSharpCode.Decompiler xuat ma C# sach theo Type/Method |
| 27 | `dotnet-malware` | [soufianetahiri/dnspy-mcp](https://github.com/soufianetahiri/dnspy-mcp.git) | `master` | `9deae6d` | `upstream/dotnet-malware/dnspy-mcp` | MCP dnSpy/ILSpy doc Metadata Token (TypeDef/MethodDef) va IL body |
| 28 | `dotnet-malware` | [mrphrazer/agentic-malware-analysis](https://github.com/mrphrazer/agentic-malware-analysis.git) | `main` | `fa1f51b` | `upstream/dotnet-malware/agentic-malware-analysis` | Quy trinh dieu tra ma doc da pha ket hop diec, capa, floss, yara, r2 |
| 29 | `dotnet-malware` | [mandiant/capa](https://github.com/mandiant/capa.git) | `master` | `4ce4cbd` | `upstream/dotnet-malware/capa` | Engine FLARE anh xa hanh vi PE/.NET/shellcode sang MITRE ATT&CK |
| 30 | `win-debug-engines` | [memoryforensics1/windbg-mcp](https://github.com/memoryforensics1/windbg-mcp.git) | `main` | `4c1d595` | `upstream/win-debug-engines/windbg-mcp` | MCP WinDbg/KDNET/TTD phan tich driver .sys, crash dump va VMware snapshot |
| 31 | `win-debug-engines` | [Akhil-Chaturvedi/Frida-MCP](https://github.com/Akhil-Chaturvedi/Frida-MCP.git) | `main` | `79fb6b9` | `upstream/win-debug-engines/Frida-MCP` | MCP Frida hook Win32/NTAPI, Interceptor/Stalker va memory scan runtime |
| 32 | `win-debug-engines` | [fosdickio/binary_ninja_mcp](https://github.com/fosdickio/binary_ninja_mcp.git) | `main` | `8c5134e` | `upstream/win-debug-engines/binary_ninja_mcp` | MCP Binary Ninja truy van HLIL/MLIL/SSA va doi ten symbol hang loat |
| 33 | `win-debug-engines` | [radareorg/radare2-mcp](https://github.com/radareorg/radare2-mcp.git) | `main` | `07462fc` | `upstream/win-debug-engines/radare2-mcp` | MCP radare2 triage nhanh, disasm cuc bo va truy van r2 |
| 34 | `python-re` | [sjkim1127/Reversecore_MCP](https://github.com/sjkim1127/Reversecore_MCP.git) | `main` | `e81501a` | `upstream/python-re/Reversecore_MCP` | MCP Python (LIEF/Capstone/YARA/angr/IL2CPP) profile tiered giam 94.4% token |
| 35 | `python-re` | [ByteLandTechnology/headless-ghidra](https://github.com/ByteLandTechnology/headless-ghidra.git) | `main` | `9beaf6c` | `upstream/python-re/headless-ghidra` | Pipeline Ghidra Headless P0-P4 xuat artifact ra dia tranh tran context |
| 36 | `python-re` | [sandbornm/angr_mcp](https://github.com/sandbornm/angr_mcp.git) | `main` | `6c39841` | `upstream/python-re/angr_mcp` | MCP Symbolic Execution bang angr giai dieu kien nhanh roi va MBA |

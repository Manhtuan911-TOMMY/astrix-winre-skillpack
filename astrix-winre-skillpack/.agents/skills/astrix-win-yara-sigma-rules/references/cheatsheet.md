# Cheatsheet — `astrix-win-yara-sigma-rules`

- **Category:** `malware-forensics`
- **Upstreams:** `trailofbits/skills`, `guelfoweb/malware-analysis-static`, `mandiant/capa`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- Wildcard hóa địa chỉ RIP-relative x64 trong YARA hex string: lệnh `48 8D 0D [4]` (`lea rcx, [rip+disp32]`) hoặc `E8 [4]` (`call rel32`).
- Sysmon Event ID cốt lõi: `EID 1` (Cmdline/ParentImage), `EID 7` (DLL Side-Load), `EID 10` (ProcessAccess LSASS), `EID 13` (Registry Run/Services), `EID 22` (DNS Query).

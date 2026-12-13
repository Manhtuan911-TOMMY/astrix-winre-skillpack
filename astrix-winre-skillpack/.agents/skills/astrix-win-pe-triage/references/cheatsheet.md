# Cheatsheet — `astrix-win-pe-triage`

- **Category:** `pe-triage`
- **Upstreams:** `EncidXVII/claude-reverse-engineering-skill`, `juank115/reverse-engineerskill`, `guelfoweb/malware-analysis-static`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- Data Directory Index chuẩn PE: `[0]=Export`, `[1]=Import`, `[2]=Resource`, `[3]=Exception(.pdata)`, `[4]=Security(Authenticode)`, `[5]=BaseReloc`, `[6]=Debug`, `[9]=TLS`, `[12]=IAT`, `[13]=DelayImport`, `[14]=COM_CLR`.
- Entropy tham chiếu: `< 6.2` mã native bình thường; `6.5 - 7.1` resource nén / Go / Rust lớn; `>= 7.2` gần như chắc chắn nén hoặc mã hóa.

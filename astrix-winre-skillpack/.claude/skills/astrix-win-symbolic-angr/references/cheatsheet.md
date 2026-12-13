# Cheatsheet — `astrix-win-symbolic-angr`

- **Category:** `python-re`
- **Upstreams:** `sandbornm/angr_mcp`, `sjkim1127/Reversecore_MCP`, `zhaoxuya520/reverse-skill`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- Mẫu solver `angr` x64 gọn chuẩn `ponytail`:
```python
import angr, claripy
p = angr.Project('target.exe', auto_load_libs=False)
buf = claripy.BVS('key', 16 * 8)
st = p.factory.blank_state(addr=0x140001500, add_options={angr.options.ZERO_FILL_UNCONSTRAINED_MEMORY})
st.memory.store(0x140050000, buf)
st.regs.rcx = 0x140050000
sm = p.factory.simulation_manager(st)
sm.explore(find=0x140001680, avoid=[0x140001695])
print(sm.found[0].solver.eval(buf, cast_to=bytes))
```

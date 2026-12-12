# 从 E4 续跑剩余实验(E1-E3 已完成)。与 run_resume.py 的区别: 单格失败记录后继续下一格
# (E4 的完整性门禁在高争用下预期抛错, 但其 CSV 已在抛错前落盘, 不应堵住 E5-E7)。
# 必须用 python -u 启动。
import json, os, sys, traceback, time

os.environ.setdefault("MPLBACKEND", "Agg")
os.chdir(os.path.dirname(os.path.abspath(__file__)))

nb = json.load(open("snowflake_proxy_voting_concurrency_poc.ipynb", encoding="utf-8"))
code_cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
idx_e4 = next(i for i, s in enumerate(code_cells) if "完整生命周期" in s and "E4" in s.splitlines()[0])
print(f"code cells={len(code_cells)}, E4 起始 code index={idx_e4}", flush=True)

ns = {"__name__": "__main__", "display": lambda *a: print(a[0] if a else "", flush=True)}
results = []
t_all = time.time()
for i in list(range(0, 5)) + list(range(idx_e4, len(code_cells))):
    src = code_cells[i]
    print(f"\n===== CELL {i}: {src.splitlines()[0][:60]} =====", flush=True)
    t0 = time.time()
    try:
        exec(compile(src, f"cell_{i}", "exec"), ns)
        dt = time.time() - t0
        print(f"===== CELL {i} OK ({dt:.0f}s) =====", flush=True)
        results.append((i, "OK", round(dt)))
    except Exception:
        dt = time.time() - t0
        print(f"===== CELL {i} FAILED ({dt:.0f}s) — 记录后继续下一格 =====", flush=True)
        traceback.print_exc()
        results.append((i, "FAILED", round(dt)))

print("\n===== 执行结束, 用时 %.0fs =====" % (time.time() - t_all), flush=True)
for i, st, dt in results:
    print(f"cell {i}: {st} ({dt}s)", flush=True)
failed = [r for r in results if r[1] == "FAILED"]
print("FAILED_CELLS:", failed, flush=True)

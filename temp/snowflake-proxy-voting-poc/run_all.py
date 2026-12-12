# 批处理执行 notebook 全部代码 cell(与手工逐格运行等价, 只是无人值守)。
# 用法: .venv/bin/python run_all.py  (输出同时进 results/poc_run.log 与 stdout 重定向文件)
# 每格独立容错: 某格失败打 traceback 后继续下一格, 最后统一汇报成功/失败格。
import json, os, sys, traceback, time

os.environ.setdefault("MPLBACKEND", "Agg")
os.chdir(os.path.dirname(os.path.abspath(__file__)))

NB_PATH = os.path.join(os.getcwd(), "snowflake_proxy_voting_concurrency_poc.ipynb")
nb = json.load(open(NB_PATH, encoding="utf-8"))
code_cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
print(f"共 {len(code_cells)} 个代码 cell, 开始顺序执行...", flush=True)

ns = {"__name__": "__main__", "display": lambda *a: print(a[0] if a else "", flush=True)}
results = []
t_all = time.time()
for i, src in enumerate(code_cells):
    label = src.splitlines()[0][:60] if src.splitlines() else ""
    print(f"\n===== CELL {i}: {label} =====", flush=True)
    t0 = time.time()
    try:
        exec(compile(src, f"cell_{i}", "exec"), ns)
        dt = time.time() - t0
        print(f"===== CELL {i} OK ({dt:.0f}s) =====", flush=True)
        results.append((i, "OK", round(dt)))
    except Exception:
        dt = time.time() - t0
        print(f"===== CELL {i} FAILED ({dt:.0f}s) =====", flush=True)
        traceback.print_exc()
        results.append((i, "FAILED", round(dt)))

print("\n===== 全部执行结束, 用时 %.0fs =====" % (time.time() - t_all), flush=True)
for i, st, dt in results:
    print(f"cell {i}: {st} ({dt}s)", flush=True)
failed = [r for r in results if r[1] == "FAILED"]
print("FAILED_CELLS:", failed, flush=True)

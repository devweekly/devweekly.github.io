# 只补跑 E7 + 诊断格: setup 5 格 + E2 函数定义段(仅定义, 不执行 E2 实验循环) + E7 格 + 诊断格。
# 背景: run_resume2 从 E4 起跑时未执行 E2 格, E7 引用的 _prepare_e2/_e2_worker 未定义而失败。
# 必须用 python -u 启动。失败即停。
import json, os, sys, traceback, time

os.environ.setdefault("MPLBACKEND", "Agg")
os.chdir(os.path.dirname(os.path.abspath(__file__)))

nb = json.load(open("snowflake_proxy_voting_concurrency_poc.ipynb", encoding="utf-8"))
code_cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
# code index: 0 config,1 connect,2 ddl,3 seed,4 harness,5 E1,6 E2,7 E3,8 E4,9 E5,10 E6,11 E7,12 diagnostics,13 cleanup
e2_src = code_cells[6]
cut = e2_src.index('for arm in ["INSERT", "UPDATE", "DELETE"]:') if 'for arm in ["INSERT", "UPDATE", "DELETE"]:' in e2_src else None
if cut is None:
    # 兜底: 找第一个顶层实验循环行
    for i, l in enumerate(e2_src.splitlines()):
        if l.startswith("for arm in"):
            cut = sum(len(x) + 1 for x in e2_src.splitlines()[:i])
            break
assert cut, "找不到 E2 实验循环起点, 请手工检查 notebook 结构"
e2_prefix = e2_src[:cut]
print(f"E2 定义段 {cut} chars, E7 code index=11, diagnostics=12", flush=True)

ns = {"__name__": "__main__", "display": lambda *a: print(a[0] if a else "", flush=True)}
plan = [(i, code_cells[i]) for i in range(0, 5)] + [("E2-defs", e2_prefix), (11, code_cells[11]), (12, code_cells[12])]
t_all = time.time()
for label, src in plan:
    print(f"\n===== CELL {label}: {src.splitlines()[0][:60]} =====", flush=True)
    t0 = time.time()
    try:
        exec(compile(src, f"cell_{label}", "exec"), ns)
        print(f"===== CELL {label} OK ({time.time()-t0:.0f}s) =====", flush=True)
    except Exception:
        print(f"===== CELL {label} FAILED =====", flush=True)
        traceback.print_exc()
        sys.exit(1)
print(f"\n===== E7+诊断 执行结束, 用时 {time.time()-t_all:.0f}s =====", flush=True)

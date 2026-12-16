"""Check that the JavaScript model gives the same numbers as the Python reference.

Runs the base case, every input at its Low and High value (the sensitivity cases), and several
policy-lever settings. Needs Python 3 and Node.js. Usage: python3 tests/check_model.py
"""
import json, math, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from model import evaluate, base_params, PARAMS  # noqa: E402
from levers import lev  # noqa: E402

LDEF = dict(view="Measurable only", tax=0, reimb=0, grant=0, cut=0, buy=0, liab=0, pen=0, prog=0, ci="No")
cases = [{"params": {}, "levers": LDEF}]
for p in PARAMS:
    if p[3] is not None:
        cases += [{"params": {p[0]: p[3]}}, {"params": {p[0]: p[4]}}]
cases += [
    {"params": {}, "levers": dict(LDEF, tax=0.5, grant=5, cut=0.03, buy=0.5, prog=0.5, ci="Yes")},
    {"params": {"p_event": 0.025}, "levers": dict(LDEF, view="All benefits", reimb=0.4, liab=2, pen=1)},
    {"params": {"p_event": 0.026, "disc": 0.1}, "levers": dict(LDEF, view="All benefits")},
]
js = json.loads(subprocess.run(["node", str(ROOT / "tests" / "js_eval.js")], input=json.dumps(cases),
                               capture_output=True, text=True, check=True).stdout)

def same(a, b):
    if isinstance(a, str) or isinstance(b, str):
        return str(a) == str(b)
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)

checked = bad = 0
for c, j in zip(cases, js):
    prm = base_params(); prm.update(c["params"])
    py = evaluate(prm)
    for k, v in py.items():
        checked += 1
        if not same(j["r"][k], v):
            bad += 1; print("model", c["params"], k, j["r"][k], v)
    if c.get("levers"):
        lv = {("cut" if k == "cut" else k): v for k, v in c["levers"].items()}
        o = lev(py, **lv)
        for s in "ne":
            for key in ("before", "gap", "value", "after", "soc"):
                checked += 1
                if not same(j["lev"][s][key], o[s][key]):
                    bad += 1; print("levers", s, key, j["lev"][s][key], o[s][key])
            for d in ("worth", "needed"):
                for k, v in o[s][d].items():
                    checked += 1
                    if not same(j["lev"][s][d][k], v):
                        bad += 1; print("levers", s, d, k, j["lev"][s][d][k], v)
print(f"checked {checked} values, {bad} mismatches")
sys.exit(1 if bad else 0)

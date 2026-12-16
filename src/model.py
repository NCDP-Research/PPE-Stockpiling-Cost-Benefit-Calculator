"""Python evaluation of the spec, used as the prototype and as the check on the workbook."""
import math
import re
from spec import P, C

TOKEN = re.compile(r"\[(\w+)\]")

PARAMS = [p for p in P if p[0] != "#"]
CALCS = [c for c in C if c[0] != "#"]
PKEYS = [p[0] for p in PARAMS]
CKEYS = [c[0] for c in CALCS]
assert len(set(PKEYS + CKEYS)) == len(PKEYS) + len(CKEYS), "duplicate keys"

TEMPLATES = {c[0]: c[4] for c in CALCS}


def _MIN(*a):
    return min(a)


def _MAX(*a):
    return max(a)


def _IF(cond, a, b):
    return a if cond else b


def _ROUNDUP(x, d):
    f = 10 ** d
    return math.ceil(x * f - 1e-12) / f


def _AND(*a):
    return all(a)


ENV = {"MIN": _MIN, "MAX": _MAX, "IF": _IF, "ROUNDUP": _ROUNDUP, "AND": _AND}


def to_python(t):
    t = TOKEN.sub(lambda m: f"v('{m.group(1)}')", t)
    t = t.replace("^", "**").replace("<>", "!=")
    # spreadsheet '=' comparisons are not used in templates except '<=' / '>='
    return t


def evaluate(params):
    cache = dict(params)

    def v(k):
        if k in cache:
            return cache[k]
        expr = to_python(TEMPLATES[k])
        try:
            val = eval(expr, ENV, {"v": v})
        except ZeroDivisionError:
            val = float("nan")
        cache[k] = val
        return val

    for k in CKEYS:
        v(k)
    return cache


def base_params():
    return {p[0]: p[2] for p in PARAMS}


def sensitivity():
    rows = []
    base = evaluate(base_params())
    for p in PARAMS:
        k, lo, hi = p[0], p[3], p[4]
        if lo is None:
            continue
        res = {}
        for tag, val in (("Low", lo), ("High", hi)):
            prm = base_params()
            prm[k] = val
            res[tag] = evaluate(prm)
        rows.append((p, res))
    return base, rows


if __name__ == "__main__":
    b = evaluate(base_params())
    show = ["n_init", "e_init", "n_vol", "e_vol", "n_exp_units", "e_exp_units", "n_writeoff", "e_writeoff",
            "n_cap", "e_cap", "n_store", "e_store", "n_mgmt", "e_mgmt", "n_event_ann", "e_event_ann",
            "n_smoke_cost", "e_smoke_cost", "n_cost", "e_cost",
            "n_cases", "e_cases", "n_B_days", "e_B_days", "n_B_wc", "e_B_wc", "n_B_will", "e_B_will",
            "b_peak", "n_peak", "e_peak", "n_B_cont", "e_B_cont", "n_B_jit", "e_B_jit", "n_B_smoke", "e_B_smoke",
            "n_benefit", "e_benefit", "n_net", "e_net", "n_net_w", "e_net_w", "n_bcr", "e_bcr", "n_npv", "e_npv",
            "n_pstar", "e_pstar", "n_soc_net", "e_soc_net", "n_gap", "e_gap", "adv_net_w", "adv_soc_w"]
    for k in show:
        print(f"{k:14s} {b[k]:,.4f}" if isinstance(b[k], float) else f"{k:14s} {b[k]}")
    base, rows = sensitivity()
    print("\nTop drivers of EHMR advantage ($/worker/yr):")
    sw = sorted(rows, key=lambda r: -abs(r[1]["High"]["adv_net_w"] - r[1]["Low"]["adv_net_w"]))
    for p, r in sw[:15]:
        print(f"{p[1][:60]:60s} low {r['Low']['adv_net_w']:8.2f}  high {r['High']['adv_net_w']:8.2f}")
    print("\nTop drivers of N95 net ($/worker/yr):")
    sw = sorted(rows, key=lambda r: -abs(r[1]["High"]["n_net_w"] - r[1]["Low"]["n_net_w"]))
    for p, r in sw[:15]:
        print(f"{p[1][:60]:60s} low {r['Low']['n_net_w']:8.2f}  high {r['High']['n_net_w']:8.2f}")

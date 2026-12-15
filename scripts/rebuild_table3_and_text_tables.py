#!/usr/bin/env python3
"""Export the Table III data (switching with a minimum hold) and the set-aside variant against prefetch.

Reads only the released tables. Writes table3_minimum_hold.csv, text_set_aside_vs_prefetch.csv and a check log
under rebuilt/ at the bundle root. Exit code 1 (and no CSVs) if any structural check fails.
"""
from __future__ import annotations

import json
import os
import sys
from typing import List

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R4 = os.path.join(ROOT, "data/results/prefetch_and_hold_variants")
R2_M1 = os.path.join(ROOT, "data/results/base_rules/summary_three_rules_by_window.csv")
STYLE = os.path.join(ROOT, "scripts/style.json")
OUT = os.path.join(ROOT, "rebuilt")
FIGTAB = os.path.join(ROOT, "data/figure_tables")
LOG = os.path.join(OUT, "table3_and_text_tables_check_log.txt")
HOLDS = (0.0, 5.0)
RHOS = (0.0, 0.5)
N_FLIGHTS = 20
TOL = 1e-9
HYST_COLS = (("n_switch", "switches_all_mean"), ("n_switch_gs", "switches_terrestrial_leo_mean"),
             ("n_switch_cr", "switches_cellular_rsu_mean"), ("n_pingpong", "reversed_within_1s_all_mean"),
             ("n_pingpong_gs", "reversed_within_1s_terrestrial_leo_mean"), ("sat_mb", "leo_volume_Mb_mean"),
             ("stall_arrival_s", "approach_stall_s_mean"), ("stall_s_per_passenger", "total_stall_s_mean"))
CMP_COLS = ("sat_mb", "stall_arrival_s", "stall_departure_s", "stall_cruise_s", "stall_s_per_passenger", "start_delay_s",
            "buffer_at_arrival_s", "buffer_end_s", "n_switch", "n_pingpong")

_lines: List[str] = []
_fail = 0


def log(line: str) -> None:
    _lines.append(line)
    print(line)


def require(ok: bool, what: str) -> None:
    global _fail
    _fail += 0 if ok else 1
    log(f"[{'PASS' if ok else 'FAIL'}] {what}")


def write(df: pd.DataFrame, name: str) -> None:
    path = os.path.join(OUT, name)
    tmp = path + f".tmp.{os.getpid()}"
    df.to_csv(tmp, index=False)
    os.replace(tmp, path)
    log(f"[WRITE] {path} ({len(df)} rows, {len(df.columns)} cols)")


def minimum_hold(u: pd.DataFrame, order: List[str], labels) -> pd.DataFrame:
    rows = []
    for k, cell in enumerate(order, 1):
        for h, var, scope in [(h, "ground_first" if h == 0 else f"ground_first_hold_every_link_{h:g}s", "none" if h == 0 else "all_links") for h in HOLDS] + \
                [(5.0, "ground_first_hold_terrestrial_only_5s", "terrestrial_only")]:
            for rho in RHOS:
                q = u[(u.variant == var) & (u.cell == cell) & (u.rho == rho)]
                r_ = {"display_order": k, "cell_id": cell, "cell_label": labels[cell], "min_hold_s": h, "hold_scope": scope, "rule_id": var,
                      "loading_ratio_rho": rho, "n_flights": len(q)}
                for src, name in HYST_COLS:
                    r_[name] = round(float(q[src].mean()), 2 if src != "stall_arrival_s" and src != "stall_s_per_passenger" else 3)
                rows.append(r_)
    return pd.DataFrame(rows)


def set_aside_vs_prefetch(u: pd.DataFrame) -> pd.DataFrame:
    key = ["cell", "realization"]
    rows = []
    for rho in sorted(u.rho.unique()):
        a = u[(u.variant == "ground_first_prefetch") & (u.rho == rho)].set_index(key)
        b = u[(u.variant == "ground_first_set_aside") & (u.rho == rho)].set_index(key).loc[a.index]
        diff = (a[list(CMP_COLS)] - b[list(CMP_COLS)]).abs()
        r_ = {"loading_ratio_rho": rho, "n_flight_cell_pairs": len(a),
              "n_pairs_identical": int((diff.max(axis=1) <= 1e-6).sum()),
              "identical_all_pairs": int(bool((diff.max(axis=1) <= 1e-6).all()))}
        for c in CMP_COLS:
            r_[f"max_abs_diff_{c}"] = round(float(diff[c].max()), 6)
        for name, df in (("prefetch", a), ("set_aside", b)):
            lf = df[df.index.get_level_values("cell").isin(["LF_sp500", "LF_sp1000"])]
            r_[f"{name}_LF_mean_leo_volume_Mb"] = round(float(lf.sat_mb.mean()), 2)
            r_[f"{name}_LF_mean_total_stall_s"] = round(float(lf.stall_s_per_passenger.mean()), 3)
        rows.append(r_)
    return pd.DataFrame(rows)


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    style = json.load(open(STYLE, encoding="utf-8"))
    order, labels = style["cells"]["order"], style["cells"]["labels"]
    u = pd.read_csv(os.path.join(R4, "units.csv"))
    log("== Table III and text tables (source prefetch_and_hold_variants/units.csv)")
    hy = minimum_hold(u, order, labels)
    require(len(hy) == 30 and set(hy.n_flights) == {N_FLIGHTS}, f"minimum_hold: 5 cells x (no hold, 5 s on every link, 5 s on terrestrial links only) x 2 rho = 30 rows, n = 20 each (got {len(hy)})")
    require(bool(((hy.switches_terrestrial_leo_mean + hy.switches_cellular_rsu_mean - hy.switches_all_mean).abs() <= 0.011).all()),
            "terrestrial-LEO switches + cellular-RSU switches = all switches in every row (rounding 0.01)")
    # the H = 0 rows at rho 0 must equal the base_rules values quoted in the manuscript (terrestrial-LEO switches, reversed within 1 s)
    base_rules = pd.read_csv(R2_M1)
    base_rules = base_rules[(base_rules.method == "ground_first") & (base_rules.t_pre_s == 0.0) & (base_rules.params == "{}")].set_index("cell")
    worst = 0.0
    for cell in order:
        q = u[(u.variant == "ground_first") & (u.cell == cell) & (u.rho == 0.0)]
        for src in ("n_switch", "n_switch_gs", "n_pingpong", "n_pingpong_gs"):
            worst = max(worst, abs(float(q[src].mean()) - float(base_rules.loc[cell, f"{src}_mean"])))
    require(worst <= TOL, f"H = 0, rho 0 rows equal base_rules summary_three_rules_by_window.csv (ground_first, t_pre_s 0), 5 cells x 4 columns (max abs diff {worst:.2e})")
    for cell in ("LF_sp1000", "LF_sp500", "LLc_sp1000"):
        q = hy[(hy.cell_id == cell) & (hy.min_hold_s == 0) & (hy.loading_ratio_rho == 0)].iloc[0]
        log(f"[TEXT] article '187 to about 300': {labels[cell]} terrestrial-LEO switches "
            f"{q.switches_terrestrial_leo_mean}, reversed within 1 s (terrestrial-LEO) {q.reversed_within_1s_terrestrial_leo_mean}; "
            f"all link names {q.switches_all_mean} and {q.reversed_within_1s_all_mean}")
    sv = set_aside_vs_prefetch(u)
    same = sv.set_index("loading_ratio_rho").identical_all_pairs
    require(all(same[r] == 1 for r in (0.25, 0.5, 0.75, 1.0)), "set-aside variant equals prefetch in every flight and cell for rho >= 0.25 (10 columns, tolerance 1e-6)")
    log(f"[INFO] identical pairs of 100 per rho: {sv.set_index('loading_ratio_rho').n_pairs_identical.to_dict()}")
    if _fail == 0:
        write(hy, "table3_minimum_hold.csv")
        write(sv, "text_set_aside_vs_prefetch.csv")
    else:
        log("[SKIP] CSVs not written because a structural check failed")
    log(f"== structural failures: {_fail}")
    with open(LOG, "w", encoding="utf-8") as h:
        h.write("\n".join(_lines) + "\n")
    return 0 if _fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Export the Fig. 2(b) loading sweep with the prefetch rule from the prefetch and hold variant runs.

Reads only the released tables. Writes rebuilt/fig3_loading_sweep.csv and a check log at the bundle root.
data/figure_tables/fig3_leo_volume_lines.csv is read for a cross-check and never written.
Exit code 1 (and no CSV) if any structural check fails.
"""
from __future__ import annotations

import json
import os
import sys
from typing import List

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R4 = os.path.join(ROOT, "data/results/prefetch_and_hold_variants")
STYLE = os.path.join(ROOT, "scripts/style.json")
OUT = os.path.join(ROOT, "rebuilt")
FIGTAB = os.path.join(ROOT, "data/figure_tables")
OUT_CSV = os.path.join(OUT, "fig3_loading_sweep.csv")
LOG = os.path.join(OUT, "fig3_loading_sweep_check_log.txt")
OLD_LINES = os.path.join(FIGTAB, "fig3_leo_volume_lines.csv")
RULES = (("ground_first", "ground_first"), ("ground_first_prefetch", "ground_first_prefetch"), ("ground_first_prefetch_stopped_at_planned_approach_start", "ground_first_prefetch_stopped_at_planned_approach_start"),
         ("satellite_first", "satellite_first"))
METRICS = (("sat_mb", "leo_volume_Mb", 2), ("stall_arrival_s", "approach_stall_s", 3), ("stall_departure_s", "departure_stall_s", 3),
           ("stall_s_per_passenger", "total_stall_s", 3), ("buffer_end_s", "landing_buffer_s", 3))
RHO_GRID = [0.0, 0.1, 0.25, 0.5, 0.75, 1.0]
N_FLIGHTS = 20
TOL = 1e-9

_lines: List[str] = []
_fail = 0


def log(line: str) -> None:
    _lines.append(line)
    print(line)


def require(ok: bool, what: str) -> None:
    global _fail
    _fail += 0 if ok else 1
    log(f"[{'PASS' if ok else 'FAIL'}] {what}")


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    style = json.load(open(STYLE, encoding="utf-8"))
    cells3, labels = style["cells"]["f3_cells"], style["cells"]["labels"]
    u = pd.read_csv(os.path.join(R4, "units.csv"))
    s = pd.read_csv(os.path.join(R4, "summary_by_variant.csv"))
    u = u[u.cell.isin(cells3) & u.variant.isin([r for r, _ in RULES]) & (u.P == 1)
          & (u.approach_sat == 0) & (u.departure_sat == 0) & (u.r_mbps == 1.2)]
    log("== Fig. 3 with the prefetch rule (source prefetch_and_hold_variants/units.csv)")
    g = u.groupby(["variant", "cell", "rho"])
    require(len(u) == 4 * 3 * 6 * N_FLIGHTS and set(g.size()) == {N_FLIGHTS} and sorted(u.rho.unique()) == RHO_GRID,
            f"units: 4 rules x 3 cells x 6 rho x 20 flights = 1440 rows (got {len(u)})")
    mean = g[[m for m, _, _ in METRICS]].mean()
    # (1) means recomputed from units equal summary_by_variant.csv
    worst = 0.0
    for (var, cell, rho), row in mean.iterrows():
        ref = s[(s.variant == var) & (s.cell == cell) & (s.rho == rho)].iloc[0]
        worst = max(worst, max(abs(row[m] - ref[f"{m}_mean"]) for m, _, _ in METRICS))
    require(worst <= TOL, f"means of 20 per-flight values equal summary_by_variant.csv, 72 groups x 5 columns (max abs diff {worst:.2e})")
    out = pd.DataFrame({"loading_ratio_rho": RHO_GRID})
    for m, suffix, dec in METRICS:
        for rid, tag in RULES:
            for cell in cells3:
                out[f"{tag}_{labels[cell]}_{suffix}"] = [round(float(mean.loc[(rid, cell, rho), m]) + 0.0, dec) for rho in RHO_GRID]
    # (2) ground-first and satellite-first equal the released fig3_leo_volume_lines.csv at its rounding
    old = pd.read_csv(OLD_LINES)
    bad = []
    for tag in ("ground_first", "satellite_first"):
        for cell in cells3:
            lab = labels[cell]
            for suffix, ref in (("leo_volume_Mb", old),):
                col = f"{tag}_{lab}_{suffix}"
                bad += [(col, rho) for rho, a, b in zip(RHO_GRID, out[col], ref[col]) if abs(a - b) > 1e-12]
    require(not bad, f"ground-first and satellite-first equal fig3_leo_volume_lines.csv (LEO volume), 36 values (mismatches {bad})")
    # (3) facts used in the text
    pf = u[u.variant == "ground_first_prefetch"]
    require(float(pf.stall_arrival_s.max()) == 0.0, "prefetch rule (window kept open): approach stall is 0 in every flight, cell and rho (max 0)")
    require(float(pf.stall_cruise_s.max()) == 0.0, "prefetch rule (window kept open): cruise stall is 0 in every flight")
    pc = u[u.variant == "ground_first_prefetch_stopped_at_planned_approach_start"]
    hit = pc[pc.stall_arrival_s > 1e-9]
    log(f"[INFO] prefetch rule (filling stopped at the planned approach start): approach stall > 0 in {len(hit)} of {len(pc)} unit rows, "
        f"flights {sorted(set(zip(hit.cell, hit.realization)))}, max {pc.stall_arrival_s.max():.3f} s, rho values {sorted(hit.rho.unique())}")
    require(float(pc.stall_cruise_s.max()) == 0.0, "prefetch rule (filling stopped at the planned approach start): cruise stall is 0 in every flight")
    raw = lambda rid, cell, rho, m: float(mean.loc[(rid, cell, rho), m])
    log("== values for the manuscript (mean of 20 flights)")
    for cell in ("LF_sp1000", "LF_sp500"):
        for rho in RHO_GRID:
            log(f"[INFO] {labels[cell]} rho {rho}: LEO volume ground_first {raw('ground_first', cell, rho, 'sat_mb'):.2f}, prefetch "
                f"{raw('ground_first_prefetch', cell, rho, 'sat_mb'):.2f} (diff {raw('ground_first_prefetch', cell, rho, 'sat_mb') - raw('ground_first', cell, rho, 'sat_mb'):+.2f}), "
                f"prefetch stopped at the planned approach start {raw('ground_first_prefetch_stopped_at_planned_approach_start', cell, rho, 'sat_mb'):.2f} (diff {raw('ground_first_prefetch_stopped_at_planned_approach_start', cell, rho, 'sat_mb') - raw('ground_first', cell, rho, 'sat_mb'):+.2f}, "
                f"approach stall {raw('ground_first_prefetch_stopped_at_planned_approach_start', cell, rho, 'stall_arrival_s'):.3f} s, total stall {raw('ground_first_prefetch_stopped_at_planned_approach_start', cell, rho, 'stall_s_per_passenger'):.3f} s), "
                f"sat-first {raw('satellite_first', cell, rho, 'sat_mb'):.2f} Mb; total stall ground_first {raw('ground_first', cell, rho, 'stall_s_per_passenger'):.2f}, "
                f"prefetch {raw('ground_first_prefetch', cell, rho, 'stall_s_per_passenger'):.2f}, sat-first {raw('satellite_first', cell, rho, 'stall_s_per_passenger'):.2f} s; "
                f"landing buffer prefetch {raw('ground_first_prefetch', cell, rho, 'buffer_end_s'):.2f} s")
    d = pf[pf.cell.isin(["LF_sp1000", "LF_sp500"]) & (pf.rho == 0.0)].set_index(["cell", "realization"]).sat_mb - \
        u[(u.variant == "ground_first") & u.cell.isin(["LF_sp1000", "LF_sp500"]) & (u.rho == 0.0)].set_index(["cell", "realization"]).sat_mb
    log(f"[INFO] prefetch minus ground-first LEO volume per flight at rho 0 (LF cells): min {d.min():.2f}, mean {d.mean():.2f}, max {d.max():.2f} Mb")
    if _fail == 0:
        tmp = OUT_CSV + f".tmp.{os.getpid()}"
        out.to_csv(tmp, index=False)
        os.replace(tmp, OUT_CSV)
        log(f"[WRITE] {OUT_CSV} ({len(out)} rows, {len(out.columns)} cols)")
    else:
        log("[SKIP] CSV not written because a structural check failed")
    log(f"== structural failures: {_fail}")
    with open(LOG, "w", encoding="utf-8") as h:
        h.write("\n".join(_lines) + "\n")
    return 0 if _fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

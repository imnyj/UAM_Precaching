"""Export exact plot data CSVs for Figs. 2 and 3 from the released base-rule tables, with cross-checks.

Reads only the released tables and writes the rebuilt tables under rebuilt/ at the bundle root,
so that they can be compared with data/figure_tables/.

Fig. 2(a)  : per-cell cruise shares at 200 m, cellular link in sync and terrestrial supply >= 1.2 Mb/s.
Fig. 2(b)  : per-cell LEO dependency at loading ratio 0 for ground-first, satellite-first, rate-max.
Fig. 3 : LEO volume per flight vs loading ratio, plus realized loading ratio bars per cell.

Usage: python3 export_fig_data.py
Exit code 1 if any structural check fails (row counts, rule independence, summary vs per-flight).
Manuscript value mismatches are reported in check_log.txt but never corrected.
"""
import json
import os
import sys
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R2 = os.path.join(ROOT, "data/results/base_rules")
FIGDATA_SRC = os.path.join(ROOT, "data/figure_tables")
STYLE = os.path.join(ROOT, "scripts/style.json")
OUT = os.path.join(ROOT, "rebuilt")
FIGTAB = os.path.join(ROOT, "data/figure_tables")

UNITS = os.path.join(R2, "units.csv")
SUMMARY_M1 = os.path.join(R2, "summary_three_rules_by_window.csv")
SUMMARY_RHO = os.path.join(R2, "summary_loading_ratio_sweep.csv")
F5_PER_FLIGHT = os.path.join(FIGDATA_SRC, "fig2a_cruise_supply_per_flight.csv")
F3_BY_CELL = os.path.join(FIGDATA_SRC, "fig3_realized_loading_ratio_by_cell.csv")
F3_PER_FLIGHT = os.path.join(FIGDATA_SRC, "fig3_realized_loading_ratio_per_flight.csv")

BASE = {"P": 1, "approach_sat": 0, "departure_sat": 0}
RATE_MAX_PARAMS = '{"decision_interval_s": 35.0}'
N_FLIGHTS = 20
RHO_GRID = [0.0, 0.1, 0.25, 0.5, 0.75, 1.0]
TOL = 1e-9

_log: List[str] = []
_fail: List[str] = []


def log(line: str) -> None:
    """Print one line and keep it for check_log.txt."""
    print(line)
    _log.append(line)


def require(ok: bool, what: str) -> None:
    """Structural check: record PASS/FAIL; failures make the script exit 1."""
    log(f"[{'PASS' if ok else 'FAIL'}] {what}")
    if not ok:
        _fail.append(what)


def compare_text(where: str, quoted: str, value: float, decimals: int) -> None:
    """Compare a manuscript value with the CSV value at the manuscript rounding; report only."""
    shown = round(float(value) + 0.0, decimals)
    ok = abs(shown - float(quoted)) < 10 ** (-decimals - 3)
    log(f"[TEXT {'O' if ok else 'X'}] {where}: manuscript {quoted}, CSV {value:.6f} -> {shown:.{decimals}f}")


def filt(df: pd.DataFrame, **cond) -> pd.DataFrame:
    """Row filter by exact column equality (floats compared with tolerance)."""
    m = np.ones(len(df), bool)
    for k, v in cond.items():
        col = df[k]
        if isinstance(v, float):
            m &= np.isclose(col.astype(float), v, atol=1e-12)
        else:
            m &= (col == v).to_numpy()
    return df[m]


def q5(x) -> Dict[str, float]:
    """mean, min, p25, median, p75, max with numpy linear quantiles (linear interpolation)."""
    x = np.asarray(x, float)
    return {"mean": x.mean(), "min": x.min(), "p25": np.quantile(x, 0.25), "median": np.quantile(x, 0.5),
            "p75": np.quantile(x, 0.75), "max": x.max()}


def load_style() -> Tuple[List[str], Dict[str, str], Dict[str, dict]]:
    """Cell order, cell labels and rule styles from scripts/style.json."""
    with open(STYLE, encoding="utf-8") as f:
        s = json.load(f)
    rules = {m["id"]: m for m in sorted(s["models"], key=lambda m: m["order"])}
    return s["cells"]["order"], s["cells"]["labels"], rules


def write_csv(df: pd.DataFrame, name: str) -> str:
    """Atomic CSV write into OUT."""
    path = os.path.join(OUT, name)
    tmp = path + ".tmp"
    df.to_csv(tmp, index=False)
    os.replace(tmp, path)
    log(f"[WRITE] {path} ({len(df)} rows, {len(df.columns)} cols)")
    return path


# ---------------------------------------------------------------- Fig. 2(a)
def fig2a(units: pd.DataFrame, summ: pd.DataFrame, order: List[str], labels: Dict[str, str]) -> pd.DataFrame:
    """Per-cell cruise shares (cellular sync, supply >= 1.2 Mb/s) from per-flight units rows."""
    log("== Fig. 2(a)")
    cols = ["cruise_cell_rate_pos_frac", "cruise_gnd_ge_r_frac"]
    sel = dict(block="three_rules_by_window", params="{}", t_pre_s=0.0, **BASE)
    ground_first = filt(units, method="ground_first", **sel)
    sf = filt(units, method="satellite_first", **sel)
    require(len(ground_first) == 5 * N_FLIGHTS, f"ground_first rows = {len(ground_first)} (expect 100)")
    m = ground_first.merge(sf, on=["cell", "realization"], suffixes=("", "_sf"))
    require(len(m) == len(ground_first), "ground_first and satellite_first rows pair on (cell, realization)")
    for c in cols:
        require(bool(np.allclose(m[c], m[c + "_sf"], atol=TOL)), f"{c} is rule-independent (ground_first == satellite_first)")
    ref = pd.read_csv(F5_PER_FLIGHT)
    mr = ground_first.merge(ref, on=["cell", "realization"], suffixes=("", "_ref"))
    require(len(mr) == len(ground_first) and all(np.allclose(mr[c], mr[c + "_ref"], atol=TOL) for c in cols),
            "per-flight values equal data/figure_tables/fig2a_cruise_supply_per_flight.csv")
    s = filt(summ, method="ground_first", params="{}", t_pre_s=0.0, **BASE).set_index("cell")
    rows = []
    for i, cell in enumerate(order, 1):
        g = ground_first[ground_first.cell == cell]
        a, b = q5(g[cols[0]]), q5(g[cols[1]])
        require(abs(a["mean"] - s.loc[cell, cols[0] + "_mean"]) < TOL and
                abs(b["mean"] - s.loc[cell, cols[1] + "_mean"]) < TOL, f"{cell} means equal the _mean columns of the summary table")
        rows.append({
            "display_order": i, "cell_id": cell, "cell_label": labels[cell], "n_flights": len(g),
            "sync_share_mean_frac": a["mean"], "sync_share_p25_frac": a["p25"], "sync_share_p75_frac": a["p75"],
            "sync_err_minus_frac": a["mean"] - a["p25"], "sync_err_plus_frac": a["p75"] - a["mean"],
            "supply_ge_1p2Mbps_share_mean_frac": b["mean"], "supply_ge_1p2Mbps_share_p25_frac": b["p25"],
            "supply_ge_1p2Mbps_share_p75_frac": b["p75"],
            "supply_err_minus_frac": b["mean"] - b["p25"], "supply_err_plus_frac": b["p75"] - b["mean"],
        })
    df = pd.DataFrame(rows)
    neg = (df[[c for c in df.columns if "_err_" in c]] < -TOL).to_numpy().any()
    log(f"[INFO] mean outside interquartile range in any cell: {bool(neg)}")
    t = df.set_index("cell_id")
    compare_text("Case study LF500 in sync", "0.06", t.loc["LF_sp500", "sync_share_mean_frac"], 2)
    compare_text("Case study LLc in sync", "0.72", t.loc["LLc_sp1000", "sync_share_mean_frac"], 2)
    compare_text("Case study LLc adequate", "0.31", t.loc["LLc_sp1000", "supply_ge_1p2Mbps_share_mean_frac"], 2)
    for c in ("LF_sp500", "LF_sp1000"):
        compare_text(f"Case study LF never adequate ({labels[c]})", "0", t.loc[c, "supply_ge_1p2Mbps_share_mean_frac"], 2)
    for c in ("LL_sp500", "LL_sp1000"):
        log(f"[TEXT -] Case study 'nearly coincide in LL' {labels[c]}: sync {t.loc[c, 'sync_share_mean_frac']:.4f}, "
            f"supply {t.loc[c, 'supply_ge_1p2Mbps_share_mean_frac']:.4f}")
    return df


# ---------------------------------------------------------------- Fig. 2(b)
def fig2b(units: pd.DataFrame, summ: pd.DataFrame, order, labels, rules) -> pd.DataFrame:
    """Per-cell LEO dependency distribution at loading ratio 0 for the three rules."""
    log("== Fig. 2(b)")
    base = filt(summ, t_pre_s=0.0, **BASE)
    rows = []
    for ri, (rid, st) in enumerate(rules.items(), 1):
        params = RATE_MAX_PARAMS if rid == "rate_max" else "{}"
        sub = filt(base, method=rid, params=params).set_index("cell")
        require(len(sub) == 5, f"{rid} summary rows = {len(sub)} (expect 5)")
        u = filt(units, block="three_rules_by_window", method=rid, params=params, t_pre_s=0.0, **BASE)
        for ci, cell in enumerate(order, 1):
            r = sub.loc[cell]
            q = q5(u[u.cell == cell]["sat_dependency"])
            ok = int(r["n"]) == N_FLIGHTS and all(abs(q[k] - r[f"sat_dependency_{k}"]) < 1e-9
                                                    for k in ("mean", "min", "p25", "median", "p75", "max"))
            require(ok, f"{rid} {cell}: summary sat_dependency_* equal recomputation from units.csv (n={int(r['n'])})")
            rows.append({
                "cell_order": ci, "rule_order": ri, "cell_id": cell, "cell_label": labels[cell],
                "rule_id": rid, "rule_label": st["short"], "rule_color_hex": st["color"], "n_flights": int(r["n"]),
                "leo_dependency_mean": r["sat_dependency_mean"], "leo_dependency_min": r["sat_dependency_min"],
                "leo_dependency_p25": r["sat_dependency_p25"], "leo_dependency_median_not_drawn": r["sat_dependency_median"],
                "leo_dependency_p75": r["sat_dependency_p75"], "leo_dependency_max": r["sat_dependency_max"],
            })
    df = pd.DataFrame(rows).sort_values(["cell_order", "rule_order"]).reset_index(drop=True)
    require(float(df["leo_dependency_max"].max()) <= 1.0 + TOL,
            f"all values <= 1 (max {df['leo_dependency_max'].max():.4f}); y axis 0-1 holds")
    t = df.set_index(["rule_id", "cell_id"])
    for c in ("LF_sp500", "LF_sp1000"):
        compare_text(f"Case study ground_first {labels[c]}", "0.89", t.loc[("ground_first", c), "leo_dependency_mean"], 2)
    compare_text("Case study ground_first LLc1000", "0.20", t.loc[("ground_first", "LLc_sp1000"), "leo_dependency_mean"], 2)
    for c in ("LL_sp500", "LL_sp1000"):
        compare_text(f"Case study ground_first {labels[c]} zero", "0", t.loc[("ground_first", c), "leo_dependency_mean"], 2)
    compare_text("Case study rate-max LL1000 (low end)", "0.68", t.loc[("rate_max", "LL_sp1000"), "leo_dependency_mean"], 2)
    compare_text("Case study rate-max LL500 (high end)", "0.83", t.loc[("rate_max", "LL_sp500"), "leo_dependency_mean"], 2)
    for c in ("LF_sp500", "LF_sp1000"):
        d = abs(t.loc[("rate_max", c), "leo_dependency_mean"] - t.loc[("satellite_first", c), "leo_dependency_mean"])
        log(f"[INFO] {labels[c]} |rate-max - satellite-first| mean dependency = {d:.6f}")
    return df


# ---------------------------------------------------------------- Fig. 3
def fig3_lines(summ_rho: pd.DataFrame, units: pd.DataFrame, labels, cells3: List[str]) -> pd.DataFrame:
    """Wide table: rho rows, mean LEO volume per flight for ground-first per cell and satellite-first per cell."""
    log("== Fig. 3 lines")
    base = filt(summ_rho, params="{}", **BASE)
    sub = base[base.cell.isin(cells3) & base.method.isin(["ground_first", "satellite_first"])]
    require(len(sub) == 36, f"summary rows for 3 cells x 2 rules x 6 rho = {len(sub)} (expect 36)")
    require(bool((sub["n"] == N_FLIGHTS).all()), "n = 20 in every row")
    u = filt(units, block="loading_ratio_sweep", params="{}", **BASE)
    out = pd.DataFrame({"loading_ratio_rho": RHO_GRID})
    for rid, tag in (("ground_first", "ground_first"), ("satellite_first", "satellite_first")):
        for cell in cells3:
            vals = []
            for rho in RHO_GRID:
                r = filt(sub, method=rid, cell=cell, rho=rho)
                require(len(r) == 1, f"{rid} {cell} rho {rho} unique row")
                v = float(r["sat_mb_mean"].iloc[0])
                uu = filt(u, method=rid, cell=cell, rho=rho)["sat_mb"]
                require(len(uu) == N_FLIGHTS and abs(uu.mean() - v) < 1e-6,
                        f"{rid} {cell} rho {rho}: sat_mb_mean equals mean of 20 units rows")
                vals.append(v)
            out[f"{tag}_{labels[cell]}_leo_volume_Mb"] = vals
    sf_cols = [f"satellite_first_{labels[c]}_leo_volume_Mb" for c in cells3]
    out["satellite_first_mean_of_3cells_leo_volume_Mb"] = out[sf_cols].mean(axis=1)
    out["satellite_first_spread_max_minus_min_Mb"] = out[sf_cols].max(axis=1) - out[sf_cols].min(axis=1)
    for _, r in out.iterrows():
        log(f"[INFO] rho {r['loading_ratio_rho']}: satellite-first per cell "
            + ", ".join(f"{c.split('_')[2]} {r[c]:.2f}" for c in sf_cols)
            + f"; spread {r['satellite_first_spread_max_minus_min_Mb']:.2f} Mb")
    ll = filt(base, method="ground_first")
    ll = ll[ll.cell.isin(["LL_sp500", "LL_sp1000"])]
    compare_text("Fig. 3 caption: LL omitted, ground-first needs no LEO (max over LL rows)", "0",
                 float(ll["sat_mb_mean"].max()), 2)
    for cell in cells3:
        compare_text(f"Case study ground_first no LEO at rho = 1 ({labels[cell]})", "0",
                     float(out.loc[out.loading_ratio_rho == 1.0, f"ground_first_{labels[cell]}_leo_volume_Mb"].iloc[0]), 2)
    return out


def fig3_bars(labels, cells3: List[str]) -> pd.DataFrame:
    """Realized loading ratio per cell (raw and clipped at 1) with the rho >= 1 count k/20."""
    log("== Fig. 3 bars")
    bc = pd.read_csv(F3_BY_CELL).set_index("cell")
    pf = pd.read_csv(F3_PER_FLIGHT)
    rows = []
    for i, cell in enumerate(cells3, 1):
        r = bc.loc[cell]
        x = pf[pf.cell == cell]["rho_realized"]
        q = q5(x)
        k = int((x >= 1.0).sum())
        ok = len(x) == int(r["n"]) == N_FLIGHTS and k == int(r["n_rho_ge_1"]) and all(
            abs(q[a] - r[f"rho_{a}"]) < 1e-9 for a in ("min", "p25", "median", "p75", "max"))
        require(ok, f"{cell}: by_cell row equals recomputation from fig3_realized_loading_ratio_per_flight.csv (k={k})")
        row = {"display_order": i, "cell_id": cell, "cell_label": labels[cell], "n_flights": int(r["n"])}
        for a in ("min", "p25", "median", "p75", "max"):
            row[f"rho_{a}_raw"] = float(r[f"rho_{a}"])
        for a in ("min", "p25", "median", "p75", "max"):
            row[f"rho_{a}_clipped_at_1"] = min(float(r[f"rho_{a}"]), 1.0)
        row["clipped_flag_max_gt_1"] = int(float(r["rho_max"]) > 1.0)
        row["median_tick_drawn"] = int(float(r["rho_median"]) < 1.0)
        row["n_rho_ge_1"] = k
        row["label_text"] = f"ρ ≥ 1: {k}/{int(r['n'])}"
        rows.append(row)
    df = pd.DataFrame(rows)
    t = df.set_index("cell_id")
    for cell, quoted in (("LF_sp1000", "0"), ("LF_sp500", "10"), ("LLc_sp1000", "19")):
        compare_text(f"Wireless supply / Case study flights reaching rho >= 1 ({labels[cell]})", quoted, t.loc[cell, "n_rho_ge_1"], 0)
    return df


def main() -> int:
    """Run all exports and checks; write check_log.txt."""
    order, labels, rules = load_style()
    cells3 = ["LF_sp500", "LF_sp1000", "LLc_sp1000"]
    units = pd.read_csv(UNITS)
    summ = pd.read_csv(SUMMARY_M1)
    summ_rho = pd.read_csv(SUMMARY_RHO)
    os.makedirs(OUT, exist_ok=True)

    write_csv(fig2a(units, summ, order, labels).round(4), "fig2a_cruise_supply_shares.csv")
    write_csv(fig2b(units, summ, order, labels, rules).round(4), "fig2b_leo_dependency.csv")
    write_csv(fig3_lines(summ_rho, units, labels, cells3).round(2), "fig3_leo_volume_lines.csv")
    write_csv(fig3_bars(labels, cells3).round(4), "fig3_realized_loading_ratio.csv")

    log(f"== structural failures: {len(_fail)}")
    path = os.path.join(OUT, "check_log.txt")
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        f.write("\n".join(_log) + "\n")
    os.replace(path + ".tmp", path)
    return 1 if _fail else 0


if __name__ == "__main__":
    sys.exit(main())

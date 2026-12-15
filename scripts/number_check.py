"""Recompute the numbers quoted in the article from the released tables.

Reads only the CSV files of this bundle (paths relative to the bundle root) and writes number_check_output.md there.
Each row gives the location in the article, the quoted value, the file, column and row condition it is read from,
the value found, and O (match at the quoted rounding) or X. Locations name the section, figure or table of the
article; the short section names are explained in the README. Rule names follow the README.
"""
import os, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, 'data')
M = os.path.join(R, 'results/base_rules'); F = os.path.join(R, 'figure_tables'); FT = F
OUT = os.path.join(ROOT, 'number_check_output.md')
rd = lambda d, f: pd.read_csv(os.path.join(d, f))
m1 = rd(M, 'summary_three_rules_by_window.csv'); r05 = rd(M, 'summary_three_rules_at_loading_ratio_0p5.csv'); m3 = rd(M, 'summary_loading_ratio_sweep.csv')
m5 = rd(M, 'summary_passengers_by_window.csv'); m9 = rd(M, 'summary_approach_leo_counterfactual.csv')
tp = rd(M, 'flight_summary_by_cell.csv'); f3 = rd(F, 'fig3_realized_loading_ratio_by_cell.csv')
rows = []
def sel(d, **k):
    for c, v in k.items():
        d = d[d[c] == v]
    return d
def add(loc, written, fname, col, cond, vals, ok):
    rows.append((loc, written, fname, col, cond, vals, 'O' if ok else 'X'))
def g(d, cell, col, method='ground_first', **k):
    x = sel(d, cell=cell, method=method, **k)
    assert len(x) == 1, (cell, method, k, len(x)); return float(x[col].iloc[0])
r = lambda v, n=2: round(v, n)
T0 = dict(t_pre_s=0.0)
x = tp.frac_arrival_steps_mean; mn = tp.frac_arrival_steps_min; mx = tp.frac_arrival_steps_max
tmin, tmax = float(tp.planned_flight_s_min.min()), float(tp.planned_flight_s_max.max())
q = [1 * 1.2 * tmin / 420, 6 * 1.2 * tmax / 420, 6 * 2.5 * tmax / 420]
add('Wireless supply', '2.1, 24.5 (longest planned six-passenger flight), 51 Mb/s', 'results/base_rules/flight_summary_by_cell.csv', 'planned_flight_s_min, planned_flight_s_max (arithmetic /420 s)', f'planned flight min {tmin}, max {tmax}', ', '.join(f'{z:.2f}' for z in q), r(q[0], 1) == 2.1 and r(q[1], 1) == 24.5 and round(q[2]) == 51)
add('Wireless supply', '12.5', '(arithmetic)', '6 x 2.5 / 1.2', '-', f'{6*2.5/1.2:.2f}', 6 * 2.5 / 1.2 == 12.5)
def nr(cell, col='n_rho_ge_1'): return int(f3[f3.cell == cell][col].iloc[0])
add('Wireless supply, Case study', 'LF1000 0 (all below one), LF500 10 (half), LLc1000 19 (most) of 20', 'figure_tables/fig3_realized_loading_ratio_by_cell.csv', 'n_rho_ge_1, n', 'cell rows', f"LF1000 {nr('LF_sp1000')}, LF500 {nr('LF_sp500')}, LLc1000 {nr('LLc_sp1000')}, n={sorted(int(z) for z in f3.n.unique())}", (nr('LF_sp1000'), nr('LF_sp500'), nr('LLc_sp1000')) == (0, 10, 19) and list(f3.n.unique()) == [20])
c = lambda cell, col: g(m1, cell, col, params='{}', **T0)
add('Case study', 'nearly coincide in LL', 'results/base_rules/summary_three_rules_by_window.csv', 'cruise_cell_rate_pos_frac_mean / cruise_gnd_ge_r_frac_mean', 'method=ground_first, t_pre_s=0, LL500 ; LL1000', f"{c('LL_sp500','cruise_cell_rate_pos_frac_mean'):.3f}/{c('LL_sp500','cruise_gnd_ge_r_frac_mean'):.3f} ; {c('LL_sp1000','cruise_cell_rate_pos_frac_mean'):.3f}/{c('LL_sp1000','cruise_gnd_ge_r_frac_mean'):.3f}", abs(c('LL_sp500','cruise_cell_rate_pos_frac_mean') - c('LL_sp500','cruise_gnd_ge_r_frac_mean')) < 0.01 and abs(c('LL_sp1000','cruise_cell_rate_pos_frac_mean') - c('LL_sp1000','cruise_gnd_ge_r_frac_mean')) < 0.01)
a, b = c('LLc_sp1000', 'cruise_cell_rate_pos_frac_mean'), c('LLc_sp1000', 'cruise_gnd_ge_r_frac_mean')
add('Case study', 'LLc 0.72 / 0.31', 'results/base_rules/summary_three_rules_by_window.csv', 'cruise_cell_rate_pos_frac_mean / cruise_gnd_ge_r_frac_mean', 'ground_first, t_pre_s=0, LLc1000', f'{a:.4f} / {b:.4f}', r(a) == 0.72 and r(b) == 0.31)
a, b = c('LF_sp1000', 'cruise_gnd_ge_r_frac_mean'), c('LF_sp500', 'cruise_gnd_ge_r_frac_mean')
add('Case study', 'LF never adequate', 'results/base_rules/summary_three_rules_by_window.csv', 'cruise_gnd_ge_r_frac_mean', 'ground_first, t_pre_s=0, LF1000 / LF500', f'{a} / {b}', a == 0 and b == 0)
d0 = {cl: c(cl, 'sat_dependency_mean') for cl in ['LL_sp500', 'LL_sp1000']}
add('Fig. 3 caption', 'LL omitted, ground-first needs no LEO there', 'results/base_rules/summary_three_rules_by_window.csv', 'sat_dependency_mean', 'ground_first, t_pre_s=0, LL cells', str(d0), all(v == 0 for v in d0.values()))
d = {cl: c(cl, 'sat_dependency_mean') for cl in m1.cell.unique()}
add('Case study', '0.89 both LF, 0.20 LLc (LL zero, read as zero elsewhere)', 'results/base_rules/summary_three_rules_by_window.csv', 'sat_dependency_mean', 'ground_first, params={}, t_pre_s=0', ', '.join(f'{k2} {v2:.4f}' for k2, v2 in d.items()), r(d['LF_sp1000']) == 0.89 and r(d['LF_sp500']) == 0.89 and r(d['LLc_sp1000']) == 0.20 and d['LL_sp500'] == 0 and d['LL_sp1000'] == 0)
d = {cl: g(r05, cl, 'sat_dependency_mean', params='{}') for cl in r05.cell.unique()}
add('Case study', '0.41 to 0.43 LF, zero elsewhere', 'results/base_rules/summary_three_rules_at_loading_ratio_0p5.csv', 'sat_dependency_mean', 'ground_first, rho=0.5', ', '.join(f'{k2} {v2:.4f}' for k2, v2 in d.items()), r(min(d['LF_sp1000'], d['LF_sp500'])) == 0.41 and r(max(d['LF_sp1000'], d['LF_sp500'])) == 0.43 and d['LLc_sp1000'] == 0 and d['LL_sp500'] == 0 and d['LL_sp1000'] == 0)
a = g(m1, 'LL_sp1000', 'sat_dependency_mean', 'rate_max', params='{"decision_interval_s": 35.0}', **T0); b = g(m1, 'LL_sp500', 'sat_dependency_mean', 'rate_max', params='{"decision_interval_s": 35.0}', **T0)
add('Case study', 'rate-max 0.68 to 0.83 in LL', 'results/base_rules/summary_three_rules_by_window.csv', 'sat_dependency_mean', 'rate_max, decision interval 35 s, t_pre_s=0, LL1000 / LL500', f'{a:.4f} / {b:.4f}', r(a) == 0.68 and r(b) == 0.83)
a, b = c('LL_sp1000', 'cruise_gnd_ge_r_frac_mean'), c('LL_sp500', 'cruise_gnd_ge_r_frac_mean')
add('Case study', 'at least 0.96 of cruise', 'results/base_rules/summary_three_rules_by_window.csv', 'cruise_gnd_ge_r_frac_mean', 'ground_first, t_pre_s=0, LL1000 / LL500', f'{a:.4f} / {b:.4f}', min(a, b) >= 0.96 and r(min(a, b)) == 0.96)
x = sel(m3, method='ground_first', rho=1.0); x = x[x.cell.isin(['LF_sp1000', 'LF_sp500', 'LLc_sp1000'])]
add('Case study', 'no LEO at loading ratio one (ground_first)', 'results/base_rules/summary_loading_ratio_sweep.csv', 'sat_mb_mean', 'ground_first, rho=1, LF1000/LF500/LLc1000', ', '.join(f'{a2} {b2}' for a2, b2 in zip(x.cell, x.sat_mb_mean)), (x.sat_mb_mean == 0).all())
for cl, w in [('LF_sp1000', 46.7)]:
    x = sel(m3, method='ground_first', cell=cl); x = x[x.rho <= 0.75]
    add('Case study', f'{cl} {w} s same for 0 to 0.75', 'results/base_rules/summary_loading_ratio_sweep.csv', 'stall_arrival_s_mean', f'ground_first, {cl}, rho 0..0.75', ', '.join(f'{a2}:{b2:.2f}' for a2, b2 in zip(x.rho, x.stall_arrival_s_mean)), x.stall_arrival_s_mean.round(2).nunique() == 1 and r(x.stall_arrival_s_mean.iloc[0], 1) == w)
for cl in ['LF_sp1000', 'LF_sp500']:
    x = sel(m3, method='satellite_first', cell=cl)
    z0 = float(x[x.rho == 0].stall_arrival_s_mean.iloc[0]); z1 = x[x.rho >= 0.25].stall_arrival_s_mean
    add('Case study', f'{cl} sat-first falls to zero from 0.25', 'results/base_rules/summary_loading_ratio_sweep.csv', 'stall_arrival_s_mean', f'satellite_first, {cl}', f'rho0 {z0:.2f}; rho>=0.25 max {z1.max()}', z0 > 0 and (z1 == 0).all())
x = sel(m5, method='ground_first', **T0).sort_values('P')
add('Open issues', '32.9 to 53.1 s (ground_first)', 'results/base_rules/summary_passengers_by_window.csv', 'stall_arrival_s_mean', 'ground_first, LF500, t_pre_s=0, P=1 / P=6', f'{x.stall_arrival_s_mean.iloc[0]:.2f} / {x.stall_arrival_s_mean.iloc[-1]:.2f}', r(x.stall_arrival_s_mean.iloc[0], 1) == 32.9 and r(x.stall_arrival_s_mean.iloc[-1], 1) == 53.1)
add('Open issues', 'full720p 0 in LF/LLc cells', 'figure_tables/fig3_realized_loading_ratio_by_cell.csv', 'n_rho_ge_1_full720p', 'cell rows', ', '.join(f'{a2} {b2}' for a2, b2 in zip(f3.cell, f3.n_rho_ge_1_full720p)), nr('LF_sp1000', 'n_rho_ge_1_full720p') == 0 and nr('LF_sp500', 'n_rho_ge_1_full720p') == 0 and nr('LLc_sp1000', 'n_rho_ge_1_full720p') == 0 and nr('LL_sp500', 'n_rho_ge_1_full720p') == 16 and nr('LL_sp1000', 'n_rho_ge_1_full720p') == 12)
def s9(cl, meth, ap): return g(m9, cl, 'stall_arrival_s_mean', meth, approach_sat=ap, **T0)
vals = {(cl, me): s9(cl, me, 0) for cl in ['LF_sp1000', 'LF_sp500', 'LLc_sp1000'] for me in ['ground_first', 'satellite_first']}
ok = round(max(vals[(c_, m_)] for c_ in ['LF_sp1000', 'LF_sp500'] for m_ in ['ground_first', 'satellite_first'])) == 47 and round(min(vals[(c_, m_)] for c_ in ['LF_sp1000', 'LF_sp500'] for m_ in ['ground_first', 'satellite_first'])) == 30
add('Open issues', '30 to 47 s in LF (ground_first/sat-first, LF500/LF1000)', 'results/base_rules/summary_approach_leo_counterfactual.csv', 'stall_arrival_s_mean', 'approach_sat=0, t_pre_s=0, ground_first/satellite_first', ', '.join(f'{k2[0]} {k2[1]} {v2:.2f}' for k2, v2 in vals.items()), ok)
cf = {(cl, me): (g(m9, cl, 'stall_arrival_s_mean', me, approach_sat=1, **T0), g(m9, cl, 'stall_arrival_s_max', me, approach_sat=1, **T0)) for cl in ['LF_sp1000', 'LF_sp500', 'LLc_sp1000'] for me in ['ground_first', 'satellite_first']}
add('Open issues', 'counterfactual: approach stall zero in every flight under both rules (LF, LLc)', 'results/base_rules/summary_approach_leo_counterfactual.csv', 'stall_arrival_s_mean, stall_arrival_s_max', 'approach_sat=1, t_pre_s=0, ground_first/satellite_first', ', '.join(f'{k2[0]} {k2[1]} {v2[0]:.2f}/{v2[1]:.2f}' for k2, v2 in cf.items()), all(v2[0] == 0 and v2[1] == 0 for v2 in cf.values()))
add('Wireless supply', 'full cabin of six', '(arithmetic)', '6 x 2.5 / 1.2 = 12.5', '-', f'{6*2.5/1.2:.2f}', 6 * 2.5 / 1.2 == 12.5)
fr = pd.read_csv(os.path.join(FT, 'fig2_caption_link_rates.csv'))
cmin, cmax = fr.cellular_rate_cruise_incl_zero_mean_Mbps.min(), fr.cellular_rate_cruise_incl_zero_mean_Mbps.max()
add('Fig. 2 caption', 'corridor cellular 0.02 to 13 Mb/s in cruise', 'figure_tables/fig2_caption_link_rates.csv', 'cellular_rate_cruise_incl_zero_mean_Mbps', 'five cells', f'{cmin:.4f} to {cmax:.4f}', round(cmin, 2) == 0.02 and round(cmax) == 13)
cs = pd.read_csv(os.path.join(R, 'table1_case_settings.csv')).set_index('item')['value'].astype(str)
TS = [('cellular.carrier_frequency', '2 GHz', ['2.0']), ('cellular.bandwidth', '20 MHz', ['20']), ('cellular.tx_power', '49 dBm', ['49']),
      ('cellular.antenna_downtilt', '10 deg', ['10']), ('cellular.site_height', '25 m', ['25']), ('cellular.site_spacing', '500 or 1000 m', ['500', '1000']),
      ('cellular.interference_load_factor', 'LF 1.0, LLc 0.8, LL 0.2', ['1.0 (LF)', '0.8 (LLc)', '0.2 (LL)']),
      ('cellular.background_user_density', '207.85 per km2 LF, none LLc LL', ['207.85 (LF)', '0 (LL, LLc)']),
      ('cellular.aircraft_share_of_cell_rate', 'LLc 0.2, LL 0.8, LF PF', ['0.2 (LLc1000)', '0.8 (LL500, LL1000)', '1.0 (LF)']),
      ('rsu.spacing', '3 km', ['3000']), ('rsu.radio', '5.9 GHz, 10 MHz', ['5.9 GHz', '10 MHz']), ('rsu.tx_power_eirp', '33 dBm EIRP', ['33']),
      ('leo.orbit_altitude', '600 km', ['600']), ('leo.rate_cruise_mean', '16.7 Mb/s', ['16.71']), ('leo.one_way_latency', '13.0 to 17.4 ms', ['13.0~17.4']),
      ('cellular.one_way_latency', '9.0 ms', ['9.00~9.01']), ('flight.cruise_altitude', '200 m', ['200']), ('flight.n_flights', '20', ['20 (']),
      ('flight.duration', '740 to 1426 s', ['740.0~1425.5']), ('flight.phase_takeoff_climb', '45 to 70 s', ['45.0~69.5']),
      ('flight.phase_descent_landing', '101 to 166 s', ['100.5~165.5']), ('playback.bitrate', '1.2 Mb/s', ['1.2']), ('playback.start_threshold', '1 s', ['1.0']),
      ('playback.fixed_playback_horizon', '60 s', ['60']), ('decision.link_decision_interval', '0.5 s', ['0.5']), ('decision.rate_max_interval', '35 s', ['35']),
      ('decision.switch_time_terrestrial_leo', '0.14 s', ['0.1415']), ('decision.switch_time_cellular_rsu', '0.099 s', ['0.099']), ('c2.reserved_rate', '0.08 Mb/s', ['0.08']),
      ('loading.rho_grid', '0, 0.1, 0.25, 0.5, 0.75, 1', ['0; 0.1; 0.25; 0.5; 0.75; 1.0']), ('loading.pre_departure_window', '420 s', ['420']),
      ('prefetch.planned_approach_length', 'approach prefetch: planned approach 105 to 166 s', ['105.0~165.5'])]
for it, w, keys in TS:
    v = cs.get(it, '')
    add('Table I', w, 'table1_case_settings.csv', 'value', it, v[:60], all(k in v for k in keys))
ca = pd.read_csv(os.path.join(FT, 'text_c2_availability_by_phase.csv'))
def cv(cell, ph, col): x = ca[(ca.cell == cell) & (ca.phase_group == ph)]; assert len(x) == 1; return float(x[col].iloc[0])
ap = {c2: cv(c2, 'approach', 'terrestrial_c2_met_frac_mean') for c2 in ['LF_sp500', 'LF_sp1000', 'LLc_sp1000', 'LL_sp500', 'LL_sp1000']}
nl = {c2: cv(c2, 'approach', 'no_link_c2_feasible_frac_mean') for c2 in ['LF_sp500', 'LF_sp1000']}
apf = {c2: cv(c2, 'approach', 'terrestrial_c2_feasible_frac_mean') for c2 in ['LF_sp500', 'LF_sp1000']}
add('Case study', 'congested approach: some terrestrial link can carry C2 in 0.42 (500 m) and 0.59 (1000 m) of steps, none in 0.58 / 0.41 (same column family, sums to 1)', 'figure_tables/text_c2_availability_by_phase.csv', 'terrestrial_c2_feasible_frac_mean', 'phase=approach', ', '.join(f'{k2} {v2:.4f}' for k2, v2 in apf.items()), round(apf['LF_sp500'], 2) == 0.42 and round(apf['LF_sp1000'], 2) == 0.59 and all(abs(apf[k2] + cv(k2, 'approach', 'no_link_c2_feasible_frac_mean') - 1) < 0.002 for k2 in apf))
add('Case study, Open issues, Table III', 'no link can carry C2 in 0.58 (500 m) and 0.41 (1000 m) of approach steps; V: 0.41 to 0.58', 'figure_tables/text_c2_availability_by_phase.csv', 'no_link_c2_feasible_frac_mean', 'phase=approach, LF500/LF1000', ', '.join(f'{k2} {v2:.4f}' for k2, v2 in nl.items()), round(nl['LF_sp500'], 2) == 0.58 and round(nl['LF_sp1000'], 2) == 0.41)
rn = {(c2, ph): cv(c2, ph, 'rsu_c2_met_frac_mean') for c2 in ['LF_sp500', 'LF_sp1000', 'LLc_sp1000', 'LL_sp500'] for ph in ['departure', 'approach']}
add('Case study', 'RSUs miss the 10 ms requirement near vertiports (only phase-boundary steps judged as cruise remain)', 'figure_tables/text_c2_availability_by_phase.csv', 'rsu_c2_met_frac_mean', 'departure / approach', f'max {max(rn.values()):.4f}', max(rn.values()) < 0.01)
hr = pd.read_csv(os.path.join(FT, 'table1_note_c_rsu_selected_share.csv'))
add('Table I', 'RSU selected in at most 0.15 of cruise steps (20-flight mean), almost none elsewhere (< 0.01)', 'figure_tables/table1_note_c_rsu_selected_share.csv', 'cruise_share_mean, departure_share_mean, approach_share_mean', f'all {len(hr)} rows, n=20', f"cruise max {hr.cruise_share_mean.max():.4f}, dep max {hr.departure_share_mean.max():.4f}, app max {hr.approach_share_mean.max():.4f}, n {sorted(hr.n.unique())}", round(hr.cruise_share_mean.max(), 2) == 0.15 and hr.departure_share_mean.max() < 0.01 and hr.approach_share_mean.max() < 0.01 and list(hr.n.unique()) == [20])
bgp = pd.read_csv(os.path.join(FT, 'text_approach_stall_in_c2_gap_steps_per_flight.csv'))
gsh = {c2: (bgp[bgp.cell == c2].stall_in_steps_without_c2_link_s.mean(), bgp[bgp.cell == c2].stall_arrival_s.mean(), len(bgp[bgp.cell == c2])) for c2 in ['LF_sp500', 'LF_sp1000']}
add('Case study', '18.2 of 32.9 s (500 m) and 10.9 of 46.7 s (1000 m) of the ground_first approach stall without loading coincided with steps without a C2 link', 'figure_tables/text_approach_stall_in_c2_gap_steps_per_flight.csv', 'stall_in_steps_without_c2_link_s, stall_arrival_s', "ground_first, rho 0, 20 flights", ', '.join(f'{k2} {v2[0]:.3f} of {v2[1]:.3f} (n={v2[2]})' for k2, v2 in gsh.items()), round(gsh['LF_sp500'][0], 1) == 18.2 and round(gsh['LF_sp1000'][0], 1) == 10.9 and round(gsh['LF_sp500'][1], 1) == 32.9 and round(gsh['LF_sp1000'][1], 1) == 46.7 and all(v2[2] == 20 for v2 in gsh.values()))
dp = {c2: cv(c2, 'departure', 'terrestrial_c2_feasible_frac_mean') for c2 in ['LF_sp500', 'LF_sp1000', 'LLc_sp1000']}
add('Case study', 'takeoff and climb 0.48 to 0.85 in LF and LLc', 'figure_tables/text_c2_availability_by_phase.csv', 'terrestrial_c2_feasible_frac_mean', 'phase=departure', ', '.join(f'{k2} {v2:.4f}' for k2, v2 in dp.items()), round(min(dp.values()), 2) == 0.48 and round(max(dp.values()), 2) == 0.85)
nv = pd.read_csv(os.path.join(R, 'table1_case_settings.csv')).set_index('item')
cl_lat = str(nv.loc['cellular.one_way_latency', 'value']); le_note = str(nv.loc['leo.one_way_latency', 'note'])
add('Table I', 'cellular 9.0 ms = 4 + 5, LEO = propagation + 6 feeder + 5 network', 'table1_case_settings.csv', 'value, note', 'cellular.one_way_latency, leo.one_way_latency', f'cell {cl_lat}; margin {10 - 9.0:.1f} ms', cl_lat.startswith('9.00') and '6 ms' in le_note and '5 ms' in le_note)
g1 = g(m5, 'LF_sp500', 'sat_mb_per_passenger_mean', 'ground_first', P=1, **T0); s1 = g(m5, 'LF_sp500', 'sat_mb_per_passenger_mean', 'satellite_first', P=1, **T0)
U7 = pd.read_csv(os.path.join(R, 'results/prefetch_and_hold_variants/units.csv')); U7 = U7[(U7.P == 1) & (U7.r_mbps == 1.2)]
U7F = 'results/prefetch_and_hold_variants/units.csv'
def u7(var, cell, rho, col): x = U7[(U7.variant == var) & (U7.cell == cell) & (abs(U7.rho - rho) < 1e-9)]; assert len(x) == 20, (var, cell, rho, len(x)); return x[col]
pf = U7[U7.variant == 'ground_first_prefetch']
add('Case study', 'prefetch approach stall zero, all cells, rho, 20 flights', U7F, 'stall_arrival_s', 'ground_first_prefetch, all', f'max {pf.stall_arrival_s.max()}, n={len(pf)}', pf.stall_arrival_s.max() == 0 and len(pf) == 600)
add('Case study', 'no planned approach shorter than actual', U7F, 'n_arrival_steps_plan >= n_arrival_steps', 'all rows', f'{(U7.n_arrival_steps_plan >= U7.n_arrival_steps).all()}', (U7.n_arrival_steps_plan >= U7.n_arrival_steps).all())
cl7 = U7[(U7.variant == 'ground_first_prefetch_stopped_at_planned_approach_start') & (U7.stall_arrival_s > 0)]
clf = cl7[cl7.rho == 0]; late = (clf.j_arrival_act > clf.j_arrival_plan).all()
add('Case study', 'filling stopped at the planned approach start: up to 10.2 s in four flights, LF1000, all approaches later than planned', U7F, 'stall_arrival_s, j_arrival_act > j_arrival_plan', 'ground_first_prefetch_stopped_at_planned_approach_start, stall > 0', f'{cl7.cell.unique().tolist()} flights {cl7.realization.unique().tolist()} max {cl7.stall_arrival_s.max():.3f} late {late}', cl7.realization.nunique() == 4 and list(cl7.cell.unique()) == ['LF_sp1000'] and round(cl7.stall_arrival_s.max(), 1) == 10.2 and late)
ex = [float((u7('ground_first_prefetch', c2, q, 'sat_mb').values - u7('ground_first', c2, q, 'sat_mb').values).mean()) for c2 in ['LF_sp1000', 'LF_sp500'] for q in [0, 0.1, 0.25, 0.5, 0.75]]
add('Case study, Abstract', '67.6 Mb more (about 68), congested cells, rho 0..0.75', U7F, 'sat_mb diff (prefetch - ground_first), mean of flights', 'LF1000/LF500, rho 0..0.75', f'{min(ex):.2f} to {max(ex):.2f}', all(round(z, 1) == 67.6 for z in ex))
xx = U7[(U7.variant == 'ground_first_prefetch') & (U7.cell.isin(['LF_sp1000', 'LF_sp500'])) & (U7.rho <= 0.75)].sort_values(['cell', 'rho', 'realization'])
yy = U7[(U7.variant == 'ground_first') & (U7.cell.isin(['LF_sp1000', 'LF_sp500'])) & (U7.rho <= 0.75)].sort_values(['cell', 'rho', 'realization'])
dv = xx.sat_mb.values - yy.sat_mb.values; pv = (xx.n_arrival_steps_plan.values * 0.5 - 60) * 1.2
add('Case study', 'per flight equals planned approach playback beyond 60 s', U7F, 'sat_mb diff vs (plan approach - 60) x 1.2', 'LF cells, rho 0..0.75', f'max abs diff {abs(dv - pv).max():.4f}', abs(dv - pv).max() < 0.05)
import numpy as np
from scipy import stats as _st
TT8 = _st.t.ppf(0.975, 19)
U8 = pd.read_csv(os.path.join(R, 'results/fixed_horizon_variants/units.csv')); U8 = U8[(U8.P == 1) & (U8.r_mbps == 1.2)]
U8F = 'results/fixed_horizon_variants/units.csv'
def u8(var, cells, rmax=0.75):
    x = U8[(U8.variant == var) & (U8.cell.isin(cells)) & (U8.rho <= rmax + 1e-9)].set_index(['cell', 'rho', 'realization']).sort_index()
    assert len(x) == 20 * len(cells) * 5, (var, len(x)); return x
LFC = ['LF_sp500', 'LF_sp1000']
b8 = U8[U8.variant == 'ground_first_fixed_horizon_166s']
add('Case study, Table III', 'fixed 166 s: no approach stall (all cells, rho, flights)', U8F, 'stall_arrival_s, pf_horizon_s', 'ground_first_fixed_horizon_166s, all', f'max {b8.stall_arrival_s.max()}, n={len(b8)}, horizon {sorted(b8.pf_horizon_s.unique())}', b8.stall_arrival_s.max() == 0 and len(b8) == 600 and list(b8.pf_horizon_s.unique()) == [166.0])
amax = max((U8.n_arrival_steps_plan * 0.5).max(), (U8.n_arrival_steps * 0.5).max())
add('Case study, Table III', '166 s = longest approach among our flights (165.5 s, rounded up to the step)', U8F, 'n_arrival_steps_plan, n_arrival_steps (x 0.5 s)', 'all rows', f'{amax}', amax == 165.5 and amax < 166 and 166 - amax <= 0.5)
dB = (u8('ground_first_fixed_horizon_166s', LFC).sat_mb - u8('ground_first_prefetch', LFC).sat_mb)
dBf = dB.groupby(level='realization').first(); spread = (dB.groupby(level='realization').max() - dB.groupby(level='realization').min()).abs().max()
mB = dBf.mean(); hB = TT8 * dBf.std(ddof=1) / np.sqrt(len(dBf))
add('Case study, Table III', '59.6 Mb more than prefetch on average, 95% 47.5 to 71.7, congested cells, rho 0..0.75', U8F, 'sat_mb diff (fixed_166 - prefetch), paired over 20 flights', 'LF500/LF1000, rho 0..0.75', f'{mB:.4f} [{mB-hB:.4f}, {mB+hB:.4f}], spread across cells/rho {spread:.2e}, n={len(dBf)}', len(dBf) == 20 and spread < 1e-6 and round(mB, 1) == 59.6 and round(mB - hB, 1) == 47.5 and round(mB + hB, 1) == 71.7)
dA = (u8('ground_first_planned_length_horizon_from_cruise_start', LFC).sat_mb - u8('ground_first_prefetch', LFC).sat_mb).abs().max()
sA = (u8('ground_first_planned_length_horizon_from_cruise_start', LFC).stall_arrival_s - u8('ground_first_prefetch', LFC).stall_arrival_s).abs().max()
add('Case study', 'planned-length horizon from cruise start matched prefetch in every flight (congested cells)', U8F, 'sat_mb, stall_arrival_s (fixed_plan vs prefetch)', 'LF500/LF1000, rho 0..0.75', f'max abs diff sat {dA:.2e}, stall {sA:.2e}', dA < 1e-6 and sA < 1e-9)
dp = [u7(v, 'LF_sp1000', 0, 'stall_departure_s').mean() for v in ['ground_first_prefetch', 'ground_first']]; dz = U7[(U7.variant == 'ground_first_prefetch') & (U7.rho >= 0.1)].stall_departure_s.max()
add('Case study', 'departure stall 39.5 s LF1000 at 0 unchanged, zero from 0.1', U7F, 'stall_departure_s', 'ground_first_prefetch vs ground_first, LF1000 rho 0; prefetch rho >= 0.1', f'{dp[0]:.3f} / {dp[1]:.3f}; max from 0.1 {dz}', round(dp[0], 1) == 39.5 and abs(dp[0] - dp[1]) < 1e-9 and dz == 0)
dd = [u7('ground_first_prefetch', c2, 0, 'sat_dependency').mean() for c2 in ['LF_sp1000', 'LF_sp500']]; dg = [u7('ground_first', c2, 0, 'sat_dependency').mean() for c2 in ['LF_sp1000', 'LF_sp500']]
add('Case study', 'prefetch raises LEO dependency to 0.94 in both congested cells', U7F, 'sat_dependency', 'rho 0, LF1000/LF500', f'pf {dd[0]:.4f}/{dd[1]:.4f}, ground_first {dg[0]:.4f}/{dg[1]:.4f}', all(round(z, 2) == 0.94 for z in dd) and all(a2 > b2 for a2, b2 in zip(dd, dg)))
hy = pd.read_csv(os.path.join(FT, 'table3_minimum_hold.csv'))
def hv(cell, rule, col): x = hy[(hy.cell_id == cell) & (hy.rule_id == rule) & (hy.loading_ratio_rho == 0)]; assert len(x) == 1; return float(x[col].iloc[0])
CL = ['LF_sp1000', 'LF_sp500', 'LLc_sp1000']
sw0 = [hv(c2, 'ground_first', 'switches_terrestrial_leo_mean') for c2 in CL]; sw5 = [hv(c2, 'ground_first_hold_every_link_5s', 'switches_terrestrial_leo_mean') for c2 in CL]; swg = [hv(c2, 'ground_first_hold_terrestrial_only_5s', 'switches_terrestrial_leo_mean') for c2 in CL]
add('Open issues, Table III', '187 to about 300 -> 121 to 174 (5 s all links)', 'figure_tables/table3_minimum_hold.csv', 'switches_terrestrial_leo_mean', 'rho 0, ground_first / ground_first_hold_every_link_5s', f'{sw0} -> {sw5}', round(min(sw0)) == 187 and 295 <= max(sw0) <= 305 and round(min(sw5)) == 121 and round(max(sw5)) == 174)
lv = [hv('LLc_sp1000', r_, 'leo_volume_Mb_mean') for r_ in ['ground_first', 'ground_first_hold_every_link_5s', 'ground_first_hold_terrestrial_only_5s']]; lf = [abs(hv(c2, 'ground_first_hold_every_link_5s', 'leo_volume_Mb_mean') - hv(c2, 'ground_first', 'leo_volume_Mb_mean')) for c2 in ['LF_sp1000', 'LF_sp500']]
add('Open issues', 'LLc LEO 288.5 -> 456.1 Mb; ground-only hold counts nearly unchanged (302.1, 186.8, 199.3)', 'figure_tables/table3_minimum_hold.csv', 'leo_volume_Mb_mean, switches', 'rho 0', f'LLc {lv}; LF diff {lf}; ground-only sw {swg}', round(lv[0], 1) == 288.5 and round(lv[1], 1) == 456.1 and max(lf) < 8 and max(abs(a_ - b_) for a_, b_ in zip(swg, sw0)) < 1)
ls = pd.read_csv(os.path.join(FT, 'table1_note_b_latency_sensitivity.csv')); ls0 = ls[ls.leo_extra_radio_ms == 0]
c5 = ls0[ls0.network_delay_ms <= 5].cellular_le_10ms_frac_of_all_steps; c6 = ls0[ls0.network_delay_ms == 6].cellular_le_10ms_frac_of_all_steps; l3 = ls0[ls0.network_delay_ms == 3]
add('Wireless supply', 'cellular delay stays within 10 ms in all steps up to 5 ms, none at 6 ms (latency only); LEO exceeds at 3 ms, min 11.0 ms', 'figure_tables/table1_note_b_latency_sensitivity.csv', 'cellular_le_10ms_frac_of_all_steps, leo_latency_min_ms', 'all cells', f'c<=5 min {c5.min()}, c6 max {c6.max()}, leo3 frac max {l3.leo_le_10ms_frac_of_all_steps.max()} min lat {l3.leo_latency_min_ms.min()}', c5.min() == 1.0 and c6.max() == 0.0 and l3.leo_le_10ms_frac_of_all_steps.max() == 0 and round(l3.leo_latency_min_ms.min(), 1) == 11.0)
ic = pd.read_csv(os.path.join(FT, 'text_cellular_c2_cause_by_phase.csv')); ica = ic[ic.phase_group == 'approach'].set_index('cell')
icr = {c_: round(ica.loc[c_, 'unmet_no_rate'] / ica.loc[c_, 'cellular_c2_unmet'], 2) for c_ in ['LF_sp500', 'LF_sp1000']}
add('Case study', 'none can ... mostly because the cellular link is out of sync there', 'figure_tables/text_cellular_c2_cause_by_phase.csv', 'unmet_no_rate / cellular_c2_unmet', 'approach, LF', f'{icr}', icr == {'LF_sp500': 1.0, 'LF_sp1000': 0.71} and all(v > 0.5 for v in icr.values()))
cp = pd.read_csv(os.path.join(FT, 'text_c2_availability_by_phase.csv')); i5 = pd.read_csv(os.path.join(FT, 'table3_longest_c2_gap_per_flight.csv')); i5a = i5[i5.phase_group == 'approach'].groupby('cell').longest_run_without_c2_link_s.max()
lr = {c_: cp[(cp.cell == c_) & (cp.phase_group == 'approach')].terrestrial_c2_unmet_longest_run_s_max.iloc[0] for c_ in ['LF_sp500', 'LF_sp1000']}
add('Table III', 'up to 112 s in a row in one 500 m approach (1000 m max 65.0 s)', 'figure_tables/text_c2_availability_by_phase.csv; figure_tables/table3_longest_c2_gap_per_flight.csv', 'terrestrial_c2_unmet_longest_run_s_max; longest_run_without_c2_link_s', 'approach, LF', f'{lr}; I5 {i5a.to_dict()}', lr == {'LF_sp500': 112.0, 'LF_sp1000': 65.0} and i5a['LF_sp500'] == 112.0 and i5a.max() == 112.0)
sv = {'loss_threshold_dB': float(cs.get('cellular.sync_loss_threshold')), 'recovery_threshold_dB': float(cs.get('cellular.sync_recovery_threshold')), 'loss_time_s': float(cs.get('cellular.sync_loss_time')), 'sampling_interval_s': float(cs.get('cellular.sync_sampling_interval'))}
add('Table I', 'below -8 dB, 1 s, back at -6 dB, sampled every 0.5 s', 'table1_case_settings.csv', 'value', 'cellular.sync_* rows', f'{sv}', sv == {'loss_threshold_dB': -8.0, 'recovery_threshold_dB': -6.0, 'loss_time_s': 1.0, 'sampling_interval_s': 0.5})
sz = U7[U7.variant == 'ground_first_set_aside']
idn = all((abs(u7('ground_first_set_aside', c2, q, col).values - u7('ground_first_prefetch', c2, q, col).values) < 1e-6).all() for c2 in U7.cell.unique() for q in [0.25, 0.5, 0.75, 1.0] for col in ['sat_mb', 'stall_arrival_s', 'stall_departure_s'])
add('Case study', 'set-aside variant = prefetch flight by flight from 0.25', U7F, 'sat_mb, stall_arrival_s, stall_departure_s', 'ground_first_set_aside vs ground_first_prefetch, rho >= 0.25, 5 cells x 20', f'identical {idn}', idn)
z0 = all((u7('ground_first_set_aside', c2, 0, col).values == u7('ground_first', c2, 0, col).values).all() for c2 in ['LF_sp1000', 'LF_sp500'] for col in ['stall_arrival_s', 'stall_departure_s'])
add('Case study', 'without loading keeps the stalls of ground-first (LF)', U7F, 'stall_arrival_s, stall_departure_s', 'ground_first_set_aside vs ground_first, rho 0, LF', f'identical {z0}', z0)
dz1 = [u7('ground_first_set_aside', c2, 0.1, 'stall_departure_s').mean() for c2 in ['LF_sp1000', 'LF_sp500']]; az1 = max(u7('ground_first_set_aside', c2, 0.1, 'stall_arrival_s').max() for c2 in ['LF_sp1000', 'LF_sp500'])
na1 = sum(int((u7('ground_first_set_aside', c2, 0.1, 'stall_arrival_s') > 0).sum()) for c2 in ['LF_sp1000', 'LF_sp500'])
add('Case study', 'at 0.1 at most 4.6 s in one approach, departure stalls 8.2 and 4.4 s', U7F, 'stall_departure_s (mean), stall_arrival_s', 'ground_first_set_aside, rho 0.1, LF1000 / LF500', f'{dz1[0]:.3f} / {dz1[1]:.3f}, approach max {az1:.3f} in {na1} flight(s)', [round(z, 1) for z in dz1] == [8.2, 4.4] and round(az1, 1) == 4.6 and na1 == 1)
v = cs.get('playback.start_threshold', '')
add('Case study', 'playback starts once 1 s is stored', 'table1_case_settings.csv', 'value', 'playback.start_threshold', v, v == '1.0')
ns = {cl: c(cl, 'n_switch_gs_mean') for cl in ['LF_sp1000', 'LF_sp500', 'LLc_sp1000']}
add('Table III', '187 to about 300 switches', 'results/base_rules/summary_three_rules_by_window.csv', 'n_switch_gs_mean', 'ground_first, t_pre_s=0, LF1000/LF500/LLc1000', '; '.join(f'{k2} {ns[k2]}' for k2 in ns), round(min(ns.values())) == 187 and 295 <= max(ns.values()) <= 305)
o = []
for me, pa in [('satellite_first', '{}'), ('rate_max', '{"decision_interval_s": 35.0}')]:
    for cl in ['LF_sp1000', 'LF_sp500', 'LLc_sp1000']:
        o.append((me, cl, g(m1, cl, 'n_switch_gs_mean', me, params=pa, **T0)))
add('Open issues', 'sat-first and rate-max about twice per flight', 'results/base_rules/summary_three_rules_by_window.csv', 'n_switch_gs_mean', 'satellite_first / rate_max decision interval 35 s, t_pre_s=0, LF1000/LF500/LLc1000', '; '.join(f'{a2} {b2} {c2:.2f}' for a2, b2, c2 in o), all(1.5 <= c2 <= 2.5 for _, _, c2 in o))

from scipy import stats
TT = stats.t.ppf(0.975, 19)
f2 = pd.read_csv(os.path.join(FT, 'fig2a_cruise_supply_shares.csv')).set_index('cell_id')
a, b = f2.loc['LF_sp500', 'sync_share_mean_frac'], f2.loc['LF_sp1000', 'sync_share_mean_frac']
add('Abstract, Case study (Corridor supply), Conclusion', 'cellular link in sync/attached 0.058 (500 m) vs 0.610 (1000 m), LF supply never adequate', 'figure_tables/fig2a_cruise_supply_shares.csv', 'sync_share_mean_frac, supply_ge_1p2Mbps_share_mean_frac', 'LF_sp500 / LF_sp1000', f"{a} / {b}; supply {f2.loc['LF_sp500','supply_ge_1p2Mbps_share_mean_frac']} / {f2.loc['LF_sp1000','supply_ge_1p2Mbps_share_mean_frac']}", round(a, 3) == 0.058 and round(b, 3) == 0.610 and f2.loc['LF_sp500','supply_ge_1p2Mbps_share_mean_frac'] == 0 and f2.loc['LF_sp1000','supply_ge_1p2Mbps_share_mean_frac'] == 0)
rb = pd.read_csv(os.path.join(FT, 'fig3_realized_loading_ratio.csv')).set_index('cell_id')
add('Abstract', '10 of 20 flights fully loaded at 500 m, none at 1000 m', 'figure_tables/fig3_realized_loading_ratio.csv', 'n_rho_ge_1, n_flights', 'LF_sp500 / LF_sp1000', f"{rb.loc['LF_sp500','n_rho_ge_1']}/{rb.loc['LF_sp500','n_flights']}, {rb.loc['LF_sp1000','n_rho_ge_1']}/{rb.loc['LF_sp1000','n_flights']}", rb.loc['LF_sp500','n_rho_ge_1'] == 10 and rb.loc['LF_sp1000','n_rho_ge_1'] == 0 and rb.loc['LF_sp500','n_flights'] == 20)
bg = cs.get('cellular.background_users_per_sector_LF', '')
add('Abstract, Case study (Corridor supply), Table I', '15 per sector at 500 m, 60 at 1000 m (four times)', 'table1_case_settings.csv', 'value', 'cellular.background_users_per_sector_LF', bg, '15 (500 m)' in bg and '60 (1000 m)' in bg)
x = sel(m3, method='ground_first', cell='LF_sp500'); x = x[x.rho <= 0.75]
add('Abstract, Case study (Loading), Conclusion', 'LF_sp500 32.9 s same for 0 to 0.75', 'results/base_rules/summary_loading_ratio_sweep.csv', 'stall_arrival_s_mean', 'ground_first, LF_sp500, rho 0..0.75', ', '.join(f'{a2}:{b2:.2f}' for a2, b2 in zip(x.rho, x.stall_arrival_s_mean)), (x.stall_arrival_s_mean.round(1) == 32.9).all() and len(x) == 5)
add('Abstract, Case study, Conclusion, Fig. 3 caption, Table III', '54 to 127 Mb per flight (mean 67.6)', U7F, 'sat_mb diff (prefetch - ground_first) per flight', 'LF1000/LF500, rho 0..0.75', f'{dv.min():.2f} to {dv.max():.2f}', round(dv.min()) == 54 and round(dv.max()) == 127)
for cl, w in [('LF_sp500', (32.9, 22.8, 43.0)), ('LF_sp1000', (46.7, 36.8, 56.6))]:
    dd_ = u7('ground_first', cl, 0, 'stall_arrival_s').values - u7('ground_first_prefetch', cl, 0, 'stall_arrival_s').values
    mu, se = dd_.mean(), dd_.std(ddof=1) / len(dd_) ** 0.5
    add('Case study', f'{cl} stall falls by {w[0]} s, 95% interval {w[1]} to {w[2]} s', U7F, 'stall_arrival_s, ground_first - ground_first_prefetch per flight, t(19)', f'{cl}, rho 0 (same for 0..0.75)', f'{mu:.2f} [{mu - TT*se:.2f}, {mu + TT*se:.2f}]', (round(mu, 1), round(mu - TT*se, 1), round(mu + TT*se, 1)) == w)
pva = pd.read_csv(os.path.join(R, 'results/prefetch_and_hold_variants/plan_vs_actual_flights.csv'))
dpa = pva.arrival_steps_plan_minus_actual * 0.5
add('Case study (Limits), Abstract, Conclusion, Open issues', 'actual approach never longer than planned, up to 10 s shorter', 'results/prefetch_and_hold_variants/plan_vs_actual_flights.csv', 'arrival_steps_plan_minus_actual x 0.5 s', 'all rows', f'min {dpa.min()}, max {dpa.max()}', dpa.min() >= 0 and dpa.max() == 10)
dap = (U7.n_arrival_steps_plan - U7.n_arrival_steps) * 0.5
add('Case study (Limits)', 'approach never longer than planned, up to 10 s shorter (all 20 flights)', U7F, '(n_arrival_steps_plan - n_arrival_steps) x 0.5 s', 'all rows, P=1, r=1.2', f'min {dap.min()}, max {dap.max()}, flights {U7.realization.nunique()}', dap.min() >= 0 and dap.max() == 10.0 and U7.realization.nunique() == 20)
SD = pd.read_csv(os.path.join(R, 'results/prefetch_and_hold_variants/summary_by_variant.csv'))
for cl, w in [('LF_sp500', 22.3), ('LF_sp1000', 39.5)]:
    x = SD[(SD.cell == cl) & (SD.variant.isin(['ground_first', 'ground_first_prefetch']))]
    z0 = x[x.rho == 0].stall_departure_s_mean; z1 = x[x.rho >= 0.1].stall_departure_s_mean
    add('Case study', f'{cl} departure stall {w} s without loading, prefetch unchanged, zero from 0.1', 'results/prefetch_and_hold_variants/summary_by_variant.csv', 'stall_departure_s_mean', f'{cl}, ground_first / ground_first_prefetch, rho 0 and >= 0.1', f'{list(z0.round(2))}; max from 0.1 {z1.max():.2f}', len(z0) == 2 and all(round(v, 1) == w for v in z0) and len(z1) == 10 and z1.max() == 0)
ll = [(hv('LL_sp500', r_, 'switches_terrestrial_leo_mean'), hv('LL_sp500', r_, 'leo_volume_Mb_mean')) for r_ in ['ground_first', 'ground_first_hold_every_link_5s']]
add('Open issues, Conclusion', 'switch-LEO trade not claimed for LL cells; LL500 switches fall with LEO unchanged', 'figure_tables/table3_minimum_hold.csv', 'switches_terrestrial_leo_mean, leo_volume_Mb_mean', 'LL_sp500, ground_first / ground_first_hold_every_link_5s, rho 0', f'{ll}', ll[1][0] < ll[0][0] and ll[0][1] == ll[1][1] == 0)
m8 = {c_: (hv(c_, 'ground_first', 'leo_volume_Mb_mean'), hv(c_, 'ground_first_hold_every_link_5s', 'leo_volume_Mb_mean')) for c_ in ['LLc_sp1000', 'LF_sp500', 'LF_sp1000']}
m8r = {c_: round((b_ - a_) / a_, 4) for c_, (a_, b_) in m8.items()}
add('Conclusion', 'In the intermediate cell, a hold on every link raised the LEO volume (288.5 -> 456.1); congested-cell rise is small (+5.6, +7.9 Mb, < 1%) and not claimed', 'figure_tables/table3_minimum_hold.csv', 'leo_volume_Mb_mean', 'ground_first / ground_first_hold_every_link_5s, rho 0', f'{m8}; rel {m8r}', round(m8['LLc_sp1000'][0], 1) == 288.5 and round(m8['LLc_sp1000'][1], 1) == 456.1 and all(0 < m8r[c_] < 0.01 for c_ in ['LF_sp500', 'LF_sp1000']))
rz = sorted(U7.realization.unique())
add('Case study (Limits), Table I', '20 flights, one from each of 20 seeds 760001 to 760020', U7F, 'realization', 'all rows', f'{len(rz)}: {rz[0]}..{rz[-1]}', len(rz) == 20 and rz[0] == 760001 and rz[-1] == 760020)
add('Open issues', 'terrestrial-only hold: LLc LEO +14.1 Mb on average, counts nearly unchanged', 'figure_tables/table3_minimum_hold.csv', 'leo_volume_Mb_mean', 'LLc, ground_first_hold_terrestrial_only_5s - ground_first, rho 0', f'{lv[2] - lv[0]:.2f}', round(lv[2] - lv[0], 1) == 14.1)
for it, w, keys in [('flight.phase_cruise', 'cruise 590 to 1276 s', ['590.0~1275.5']), ('leo.min_elevation', '10 deg minimum elevation', ['10']), ('rsu.antenna_height', '10 m RSU height', ['10']),
                    ('flight.planned_cruise_speed', 'cruise 198 km/h (55 m/s)', ['55']), ('flight.planned_climb_descent_rate', 'climb 18, descent 7.2 km/h (5 / 2 m/s)', ['5 / 2']),
                    ('flight.planned_duration', '1429.5 s longest planned', ['1429.5']), ('c2.max_latency_by_phase', '10 ms near vertiports, 1 s cruise', ['10', '1000'])]:
    v = cs.get(it, '')
    add('Table I', w, 'table1_case_settings.csv', 'value', it, v[:60], all(k in v for k in keys))
add('Table I', 'km/h conversion', '(arithmetic)', 'm/s x 3.6', '-', f'{55*3.6:.1f}, {5*3.6:.1f}, {2*3.6:.1f}', (round(55*3.6, 1), round(5*3.6, 1), round(2*3.6, 1)) == (198.0, 18.0, 7.2))

nflt = sorted(int(z) for z in set(m1.n) | set(m3.n) | set(m9.n) | set(m5.n))
add('Case study', 'the same 20 flights', 'summary_*.csv (base_rules)', 'n', 'all rows', f'{nflt}', nflt == [20])
with open(OUT, 'w', encoding='utf-8') as fh:
    fh.write('# Number check\n\n')
    fh.write('Values re-read from the released tables. A match is judged at the rounding used in the article.\n\n')
    fh.write('| Location | Quoted | File (under data/) | Column | Rows | Value found | Match |\n|---|---|---|---|---|---|---|\n')
    for row in rows:
        fh.write('| ' + ' | '.join(str(x).replace('|', '/') for x in row) + ' |\n')
print(sum(1 for x in rows if x[-1] == 'X'), 'mismatch of', len(rows))
for x in rows:
    if x[-1] == 'X': print(x)

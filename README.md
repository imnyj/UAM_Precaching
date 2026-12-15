# Supplementary data and scripts

Repository: https://github.com/imnyj/UAM_Precaching

This repository holds the per-flight results and settings behind the figures, tables, and in-text numbers of the
article on in-flight video delivery for urban air mobility (UAM) over cellular, roadside-unit (RSU), and low Earth
orbit (LEO) links. It contains per-flight result tables, the aggregated tables behind the figures, the case-study
settings, and scripts that recompute the aggregated tables and the quoted numbers from the per-flight tables.

All tables are from the runs with an RSU latency of 20 ms. As the article states, the results are identical at the
two RSU latency values of 20 and 100 ms, so only one condition is included.

## 1. What can and cannot be reproduced

- You can recompute the aggregated figure tables listed in Section 5 from the per-flight tables, and compare the
  result with the copies in `data/figure_tables/`.
- You can re-read every number that the article quotes from these tables with `scripts/number_check.py`.
- You cannot rerun the simulations. The per-step link tables that the rules were run on are not part of this bundle,
  so new flights, new cells, or new rules cannot be generated from it.
- Seven figure tables were computed from the per-step link tables or from per-step traces of the rules and are given
  as they are: `fig2_caption_link_rates.csv`, `text_c2_availability_by_phase.csv`,
  `table1_note_b_latency_sensitivity.csv`, `table1_note_c_rsu_selected_share.csv`,
  `text_cellular_c2_cause_by_phase.csv`, `table3_longest_c2_gap_per_flight.csv`, and
  `text_approach_stall_in_c2_gap_steps_per_flight.csv`.
  The same holds for the latency and phase-duration rows of `table1_case_settings.csv`.

The simulator is shared with an unpublished study and is available on request.

No license is attached to this bundle and all rights are reserved by the authors. For reuse beyond checking the
article, or for access to the simulator, contact the corresponding author of the article.

## 2. Layout

| Path | Content |
|---|---|
| `data/table1_case_settings.csv` | Case-study settings (Table I) |
| `data/figure_tables/` | Aggregated tables behind Fig. 2, Fig. 3, Table I (notes b and c), Table III, and numbers quoted in the text |
| `data/results/base_rules/` | Ground-first, satellite-first and rate-max in five cells: loading windows, loading ratios, cabin sizes, approach counterfactual |
| `data/results/prefetch_and_hold_variants/` | Loading-ratio sweep with ground-first, satellite-first, the prefetch rule and the variants of Section 3 |
| `data/results/fixed_horizon_variants/` | The same sweep with the two fixed-horizon variants added |
| `scripts/` | Number check and table rebuild scripts, `style.json` (cell order, labels, rule colours) |

All runs use the same 20 flights (seeds 760001 to 760020) in every cell, so rules can be compared flight by flight.
A step is 0.5 s.

## 3. Names

### Cells

`LF_sp500`, `LF_sp1000`, `LLc_sp1000`, `LL_sp500`, `LL_sp1000`: scenario (LF congested, LLc intermediate, LL light)
and cellular site spacing in metres. The short labels are LF500, LF1000, LLc1000, LL500, LL1000.

### Rules

The columns `method`, `variant`, and `rule_id` use the following values. The right column quotes how the article
describes the rule.

| Value | Rule in the article |
|---|---|
| `ground_first` | Ground-first |
| `satellite_first` | Satellite-first |
| `rate_max` | Rate-max, which compares the achievable rates every 35 s (`params` gives `decision_interval_s`) |
| `ground_first_prefetch` | Ground-first with prefetch, the prefetch rule |
| `ground_first_prefetch_stopped_at_planned_approach_start` | "A variant that stops filling at the planned approach start" |
| `ground_first_fixed_horizon_166s` | "A fixed 166 s horizon, the longest approach among our flights" |
| `ground_first_planned_length_horizon_from_cruise_start` | "A planned-length horizon filled from cruise start" |
| `ground_first_set_aside` | "A ground-first variant [that] sets aside [...] loaded content until the approach" |
| `ground_first_hold_every_link` (`_5s` in `variant`) | Ground-first with "a 5 s minimum hold on every link" |
| `ground_first_hold_terrestrial_only` (`_5s` in `variant`) | Ground-first with "a hold on terrestrial links only" |

`method` names the rule and `variant` adds the hold time where there is one (`params` gives `hold_s`).
In all four rules of the article, when the onboard stored content is about to fall below a minimum level, the
aircraft uses LEO for that step if LEO is permitted.

## 4. Files and what they support

| File | Supports |
|---|---|
| `data/table1_case_settings.csv` | Table I |
| `data/figure_tables/fig2a_cruise_supply_shares.csv` | Fig. 2(a); abstract, Case study (Corridor supply) and Conclusion (cellular link in sync 0.058 against 0.610) |
| `data/figure_tables/fig2a_cruise_supply_per_flight.csv` | Per-flight values behind the file above (cross-check in `rebuild_fig2_fig3_tables.py`) |
| `data/figure_tables/fig2b_leo_dependency.csv` | Fig. 2(b) |
| `data/figure_tables/fig2_caption_link_rates.csv` | Fig. 2 caption (corridor cellular rate 0.02 to 13 Mb/s), LEO rate in Table I |
| `data/figure_tables/fig3_loading_sweep.csv` | Fig. 3, middle and bottom panels |
| `data/figure_tables/fig3_leo_volume_lines.csv` | Fig. 3, satellite-first line and its spread across cells |
| `data/figure_tables/fig3_realized_loading_ratio.csv` | Fig. 3, top band; abstract (10 of 20 flights fully loaded at 500 m) |
| `data/figure_tables/fig3_realized_loading_ratio_by_cell.csv` | Wireless supply, Case study (Loading) and Open issues (flights reaching a loading ratio of one) |
| `data/figure_tables/fig3_realized_loading_ratio_per_flight.csv` | Per-flight values behind the two files above (input of `rebuild_fig2_fig3_tables.py`) |
| `data/figure_tables/table1_note_b_latency_sensitivity.csv` | Table I, note b (network delay up to which the delay of each link stays within 10 ms) |
| `data/figure_tables/table1_note_c_rsu_selected_share.csv` | Table I, note c (an RSU is selected in at most 0.15 of cruise steps) |
| `data/figure_tables/table3_longest_c2_gap_per_flight.csv` | Table III (no link carries C2 for up to 112 s in a row in one 500 m approach) |
| `data/figure_tables/table3_minimum_hold.csv` | Table III and Open issues (switch counts and LEO volume with a minimum hold) |
| `data/figure_tables/text_set_aside_vs_prefetch.csv` | Case study (Loading) (the set-aside variant against the prefetch rule) |
| `data/figure_tables/text_c2_availability_by_phase.csv` | Case study (Corridor supply), Open issues and Table III (share of steps in which a link can carry C2, per phase) |
| `data/figure_tables/text_cellular_c2_cause_by_phase.csv` | Case study (Corridor supply) (no link can carry C2 mostly because the cellular link is out of sync) |
| `data/figure_tables/text_approach_stall_in_c2_gap_steps_per_flight.csv` | Case study (Corridor supply) (part of the ground-first approach stall that coincides with steps without a C2 link) |
| `data/results/base_rules/summary_three_rules_by_window.csv` | Case study (Corridor supply) (supply shares, LEO dependency), Table III and Open issues (switch counts) |
| `data/results/base_rules/summary_three_rules_at_loading_ratio_0p5.csv` | Case study (Corridor supply) (LEO dependency at a loading ratio of 0.5) |
| `data/results/base_rules/summary_loading_ratio_sweep.csv` | Case study (Loading), abstract and Conclusion (approach stall against loading ratio) |
| `data/results/base_rules/summary_passengers_by_window.csv` | Open issues (approach stall for one to six passengers) |
| `data/results/base_rules/summary_approach_leo_counterfactual.csv` | Open issues (LEO permitted during approach) |
| `data/results/base_rules/flight_summary_by_cell.csv` | Wireless supply (rates needed to load a whole flight in 420 s) |
| `data/results/base_rules/units.csv` | Per-flight rows behind the summaries above |
| `data/results/prefetch_and_hold_variants/units.csv` | Case study (Loading) (prefetch results), abstract, Conclusion, Fig. 3 caption, Table III |
| `data/results/prefetch_and_hold_variants/summary_by_variant.csv` | Case study (Loading) (departure stalls) |
| `data/results/prefetch_and_hold_variants/plan_vs_actual_flights.csv` | Case study (Limits) (actual approach never longer than planned) |
| `data/results/fixed_horizon_variants/units.csv` | Case study (Loading) and Table III (fixed-horizon variants) |

The printed article shows section titles without numbers, so this file and the output of `scripts/number_check.py`
name sections by short names: Wireless supply (Wireless Supply Along a UAM Flight), Precaching premises (Where
Existing Precaching Breaks), Case study (Case Study: Where the Unloaded Share Goes), Open issues (Open Issues), and
Conclusion. Within the case study, Corridor supply is the subsection Corridor Supply and LEO Dependency, Loading is
Loading Ratio and Approach Stalls, and Limits is Limits of the Case Study.

## 5. Scripts

Python 3 with pandas, numpy and scipy (tested with Python 3.12, pandas 2.3, numpy 2.4, scipy 1.17). Run from any
folder; paths are resolved from the bundle root.

| Script | Reads | Writes |
|---|---|---|
| `scripts/number_check.py` | all tables under `data/` | `number_check_output.md` (one row per quoted number, O for a match) |
| `scripts/rebuild_fig2_fig3_tables.py` | `results/base_rules`, per-flight tables in `figure_tables` | `rebuilt/fig2a_cruise_supply_shares.csv`, `fig2b_leo_dependency.csv`, `fig3_leo_volume_lines.csv`, `fig3_realized_loading_ratio.csv` |
| `scripts/rebuild_fig3_loading_sweep.py` | `results/prefetch_and_hold_variants`, `figure_tables/fig3_leo_volume_lines.csv` | `rebuilt/fig3_loading_sweep.csv` |
| `scripts/rebuild_table3_and_text_tables.py` | `results/prefetch_and_hold_variants`, `results/base_rules` | `rebuilt/table3_minimum_hold.csv`, `rebuilt/text_set_aside_vs_prefetch.csv` |

The rebuild scripts can be run in any order; each creates `rebuilt/` itself. The rebuilt tables should equal the
copies in `data/figure_tables/` byte for byte. Each rebuild script also writes a check log and exits with code 1
when a structural check fails. `number_check_output.md` and `rebuilt/` are outputs and are listed in `.gitignore`.

## 6. Columns

### 6.1 Per-flight tables (`units.csv`)

One row is one flight under one rule and one condition.

| Column | Meaning |
|---|---|
| `block` | Experiment block (see 6.2) |
| `cell`, `scen`, `sp` | Cell name, scenario, site spacing (m) |
| `realization` | Flight seed (760001 to 760020) |
| `method`, `variant`, `params` | Rule (Section 3); `params` is a JSON object with `decision_interval_s` or `hold_s` |
| `P`, `r_mbps` | Passengers and video bitrate per passenger (Mb/s) |
| `kappa`, `kappa_eff` | Onboard cache capacity as a multiple of the planned playback demand (`inf` means no cap), and the same value rescaled by planned over actual flight length |
| `t_pre_s` | Length of the pre-departure loading window (s); empty when the loading ratio is set directly |
| `rho` | Loading ratio; empty when the window length is set instead |
| `approach_sat` | 1 in counterfactual rows where LEO is permitted for passenger content during the approach |
| `departure_sat` | 0 in every row of this bundle |
| `n_steps_planned`, `n_steps_actual` | Planned and actual flight length in steps |
| `a0_s` | Playback stored at the start of the flight (s per passenger) |
| `demand_mb` | Playback demand of the flight, P x r x actual length (Mb) |
| `sat_mb`, `sat_mb_per_passenger` | Volume received over LEO (Mb) |
| `sat_dependency` | `sat_mb` divided by `demand_mb` |
| `sat_used`, `n_sat_steps` | 1 if LEO was used; number of steps with LEO reception |
| `recv_total_s_per_passenger`, `recv_total_mb_per_passenger` | Total playback received in flight, in seconds and Mb |
| `stall_s_per_passenger` | Total stall time (s) |
| `stall_departure_s`, `stall_cruise_s`, `stall_arrival_s` | Stall time in takeoff and climb, cruise, and descent and landing (s) |
| `j_start`, `start_delay_s`, `start_delay_in_departure` | Step at which playback starts, the same in seconds, and 1 if that step lies in the departure phase |
| `departure_gap_s` | `stall_departure_s` plus `start_delay_s` |
| `n_departure_steps`, `n_cruise_steps`, `n_arrival_steps` | Steps per phase (actual trajectory) |
| `frac_departure_steps`, `frac_arrival_steps` | Share of steps in the departure and approach phases |
| `n_sat_recv_in_departure`, `n_sat_recv_in_arrival`, `n_sat_recv_outside_cruise` | Steps with LEO reception in each phase group |
| `n_arrival_steps_sat_c2_ok`, `n_departure_steps_sat_c2_ok` | Approach and departure steps in which LEO would meet the C2 requirement |
| `pad_supply_mbps` | Mean terrestrial supply over the first 10 steps (5 s) of the flight, which lie in the takeoff phase (Mb/s) |
| `cruise_cell_rate_pos_frac` | Share of cruise steps with a cellular rate above zero (cellular link in sync) |
| `cruise_gnd_ge_r_frac` | Share of cruise steps in which the terrestrial supply is at least the bitrate |
| `departure_gnd_mean_mbps` | Mean terrestrial supply during departure (Mb/s) |
| `n_switch` | Number of steps at which the active link (cellular, RSU, LEO) changes |
| `n_switch_cr` | Changes between cellular and RSU |
| `n_switch_gs` | All other changes, that is, between a terrestrial link and LEO |
| `n_pingpong` | Changes reversed within 1 s (A to B, then B to A within two steps) |
| `n_pingpong_gs` | Reversed changes that involve LEO |
| `label_source` | Where the per-step link labels come from; `executor` means the per-step run itself |

Additional columns in `prefetch_and_hold_variants` and `fixed_horizon_variants`:

| Column | Meaning |
|---|---|
| `j_release` | Step at which the content set aside is released (set-aside variant); empty for the other rules |
| `n_arrival_steps_plan` | Planned approach length in steps |
| `j_arrival_plan`, `j_arrival_act` | Planned and actual first approach step |
| `buffer_at_arrival_s`, `buffer_end_s` | Playback stored at the first approach step and at landing (s per passenger) |
| `hold_s`, `hold_ground_only` | Minimum hold time (s); 1 if the hold applies to terrestrial links only |
| `n_held_steps` | Steps in which the hold kept the current link |
| `pf_start_step`, `pf_end_step`, `pf_horizon_s` | First and end step of the window in which the raised horizon is filled, and that horizon (s); empty for rules without it |
| `n_prefetch_recv_steps`, `prefetch_recv_mb` | Steps and volume received over LEO as prefetch |

`plan_vs_actual_flights.csv` repeats a subset of these columns for every flight and adds
`arrival_steps_plan_minus_actual` and `arrival_start_actual_minus_plan_steps`.

### 6.2 Summary tables

Each row of `summary_*.csv` aggregates the 20 flights of one cell, rule and condition. `n` is the number of flights
and `n_common_set` the number of flights shared by all rows of the block. Columns are the per-flight columns with a
suffix: `_mean`, `_min`, `_p25`, `_median`, `_p75`, `_max` (linear-interpolation quantiles), and `_sum`.
`sat_dependency_pooled` is the summed LEO volume divided by the summed demand. `n_sat_used`, `n_stall_arrival`,
`n_stall_departure`, `n_stall_any`, and `n_departure_gap` count the flights in which the quantity is above zero.
`summary_by_variant.csv` uses the same convention with mean, min and max only.

Blocks (column `block`; a summary file is named after its block):

| Block | Condition |
|---|---|
| `three_rules_by_window` | Ground-first, satellite-first and rate-max in five cells, loading window 0 or 420 s |
| `three_rules_at_loading_ratio_0p5` | The same rules and cells at a loading ratio of 0.5 |
| `loading_window_sweep` | Ground-first and satellite-first, loading windows of 0 to 1200 s |
| `loading_ratio_sweep` | Loading ratios 0, 0.1, 0.25, 0.5, 0.75, 1 |
| `passengers_by_window`, `passengers_at_loading_ratio_0p5` | One to six passengers in LF500 |
| `approach_leo_counterfactual`, `approach_leo_counterfactual_ground_first` | LEO permitted during approach against the base case |

`flight_summary_by_cell.csv` gives, per cell over the 20 flights, the terrestrial supply
during the first 5 s of the flight (`pad_supply_mbps_*`), the planned and actual duration of the whole flight (`planned_flight_s_*`, `actual_flight_s_*`),
and the share of steps in the departure and approach phases.

### 6.3 Figure tables

Column names carry the quantity, the statistic and the unit. `leo_volume_Mb` is the LEO volume per flight,
`approach_stall_s`, `departure_stall_s` and `total_stall_s` are stall times, `loading_ratio_rho` is the loading ratio,
and `_frac` marks a share between 0 and 1. In `fig3_loading_sweep.csv` and `fig3_leo_volume_lines.csv` each column is
one rule in one cell.
In `table3_minimum_hold.csv`, `switches_terrestrial_leo_mean` and `reversed_within_1s_terrestrial_leo_mean` are the
means of `n_switch_gs` and `n_pingpong_gs`, `switches_cellular_rsu_mean` is the mean of `n_switch_cr`, and `hold_scope`
is `none`, `all_links`, or `terrestrial_only`.
In `text_c2_availability_by_phase.csv`, each quantity is given as mean, min and max over the 20 flights, and phases
are takeoff and climb (`departure`), `cruise`, and descent and landing (`approach`). `*_c2_met_frac` is the share of
steps in which the link is in sync, has at least the C2 rate of 0.08 Mb/s, and stays within the C2 latency of the
phase. `*_c2_feasible_frac` is the share of steps in which the link can carry C2 in the model, that is, it meets the
requirement and is among the links that the simulator allows in that step. `no_link_c2_feasible_frac` and
`no_link_c2_feasible_s` give the share and the time of steps in which no link, terrestrial or LEO, can carry C2.
`terrestrial_c2_unmet_longest_run_s` is, despite its name, the longest run of consecutive steps in which no
terrestrial link can carry C2. `leo_latency_min_ms` is the smallest LEO latency in the phase.
In `table1_note_c_rsu_selected_share.csv`, one row is one cell, rule and condition; `cruise_share_mean`,
`departure_share_mean` and `approach_share_mean` are the shares of steps of that phase in which an RSU is the selected
link, averaged over the `n` flights, and `cruise_share_max_flight` is the largest value of a single flight. `run` and
`block` name the result folder and block that the condition belongs to.
In `text_cellular_c2_cause_by_phase.csv`, `n_steps_10ms` counts the steps of the 20 flights under the 10 ms
requirement, `cellular_c2_met` and `cellular_c2_unmet` split them by whether the cellular link meets the C2
requirement, and the unmet steps are split into `unmet_no_rate` (the cellular link has no rate, that is, it is out of
sync or within the 1 s radio-link-failure timer), `unmet_rate_below_c2_rate` (a rate above zero but below 0.08 Mb/s),
`unmet_latency_above_10ms`, and `unmet_other`.
These are step counts summed over flights and are not the per-flight shares reported in the case study (Corridor
Supply and LEO Dependency).
In `table3_longest_c2_gap_per_flight.csv`, `longest_run_without_c2_link_s` is the longest run of consecutive steps of
the phase in which no link can carry C2, per flight.
In `text_approach_stall_in_c2_gap_steps_per_flight.csv`, one row is one ground-first flight without loading in a
congested or intermediate cell; `stall_in_steps_without_c2_link_s` is the part of the approach stall that falls in
steps in which no link can carry C2.
In `table1_note_b_latency_sensitivity.csv`, the one-way latency of the approach steps is recomputed for network delays
of 3 to 7 ms (base 5 ms) and for 4 ms of additional LEO radio processing, and compared with 10 ms.
In `fig2_caption_link_rates.csv`, rates are the achievable link rates before the C2 share is subtracted, averaged over
the steps of each flight and then over the 20 flights.

### 6.4 Settings table

`data/table1_case_settings.csv` has the columns `item`, `value`, `unit`, `basis`, `in_manuscript`, `status`, and `note`.
`basis` is one of the following.

| Basis | Meaning |
|---|---|
| `cited source: <key>` | The article attaches this citation to the value |
| `input following general 3GPP targets (Table I, note a)` | Simulator input taken from general 3GPP targets, not a value set for UAM |
| `input taken from the service requirements of 3GPP TS 22.186 (Table I, note c)` | RSU latency of 20 or 100 ms, not a measured or typical ITS-G5 value |
| `simulator input, no source cited in the article` | Simulator input for which the article gives no source |
| `derived from simulator inputs` | Converted from other inputs |
| `computed from per-step link tables`, `computed from flight tables` | Read from the simulation output |
| `rule definition` | Follows from the definition of a rule |

`in_manuscript` says whether the article states the value (`yes`, `partial`, `no`).
`status` is empty except for two inputs marked `assumed, no standard basis`: the RSU interference load factor of 0.2 and
the switching time of 0.099 s between cellular and RSU. These are assumptions of the authors.

The four `cellular.sync_*` rows give the rule of Table I, note b. Cellular sync is judged on SINR at full-load
interference, sampled every 0.5 s without averaging. The link gets no rate while that SINR stays below -8 dB and,
after 1 s below it, until it is back at -6 dB or above, so the C2 gaps are an upper estimate.

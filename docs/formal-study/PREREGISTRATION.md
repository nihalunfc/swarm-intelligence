# Pre-registration: formal study of learned swarms against tuned rules

**Registered:** 2026-12-09, before any of the experiments below were run. The commit that adds this file is
the timestamp. Changes after that date go in [Deviations](#deviations) with a date and a reason; nothing above
that section is edited once the first new run has started.

**Author:** Nihal. **Repository:** https://github.com/nihalunfc/swarm-intelligence (MIT).

## 1. Purpose

The existing paper (`paper/main.tex`, November 2026) reports that a parameter-shared value-decomposition
swarm beats hand-written rules on grid batteries but not on wildfire drones or hotel housekeeping. Five weak
spots limit that claim:

1. Grid results use one year (2020) of one ERCOT zone, with a three-month test.
2. The swarm and the rules aim at a "flat level" equal to each day's true mean load, which is future
   information. The best grid rule cuts the annual peak by 0 MW, so it was not tuned for peaks.
3. Rule settings were written by hand, not tuned on validation data; MPC used a "same hour yesterday" forecast.
4. In wildfire, rules read the true state while learned swarms get noisy sensors.
5. Several variants have 3 training seeds, and p-values are not corrected for multiple comparisons.

This study fixes those weak spots with a protocol fixed in advance. The hypotheses are stated so that each
can fail. Every result is reported, whichever way it goes.

## 2. Data

| ID | Data | Years | Source | Licence |
| :-- | :-- | :-- | :-- | :-- |
| D1 | ERCOT COAST weather-zone native load, hourly | 2018–2024 | ERCOT "Hourly Load Data Archives" (ercot.com) | public |
| D2 | Ontario Demand, hourly | 2015–2025 | IESO public reports (`PUB_Demand_<year>.csv`) | IESO public data |
| D3 | Hourly weather at Houston (29.76 N, 95.37 W) and Toronto (43.65 N, 79.38 W): shortwave radiation, temperature at 2 m, wind at 10 m | as D1, D2 | Open-Meteo historical weather API (ERA5-based) | CC BY 4.0 |
| D4 | ERCOT COAST 2020 + NREL NSRDB Houston (the existing sample) | 2020 | already in the repository | public |

Weather replaces NREL NSRDB because NSRDB needs an API key. Open-Meteo is reanalysis, not a forecast, so
"weather" inputs are observed values. This is kept in the paper as a limitation (an agent would see a
forecast in deployment).

**Processing (fixed):** timestamps are local prevailing time, hour ending, as published. On the autumn DST
change the duplicated hour is averaged; the missing spring hour is linearly interpolated. Gaps of up to 3
hours are interpolated; a day with a longer gap is dropped from evaluation (and counted in the report). No
outlier removal: Winter Storm Uri (February 2021, training data) stays in. Each built file gets a SHA-256
checksum in `apps/energy/data/open/SHA256SUMS`.

**Splits (fixed):**

| Grid | Train | Validation | Test |
| :-- | :-- | :-- | :-- |
| ERCOT COAST (D1+D3) | 2018–2021 | 2022 | 2023 and 2024 |
| Ontario (D2+D3) | 2015–2022 | 2023 | 2024 and 2025 |
| ERCOT 2020 replication (D1+D3, and D4) | Jan–Aug 2020 | Sep 2020 | Oct–Dec 2020 |

Each test year is evaluated as 12 calendar-month episodes (batteries start every month at 50% charge), so
the bootstrap can resample months as well as seeds. A test year is run once per trained seed, after all
settings are frozen.

## 3. Controllers

**Fleets (fixed).** ERCOT: 10 batteries × 100 MW / 400 MWh, 90% round trip (as in the paper). Ontario: 12
batteries × 101.4 MW / 405.7 MWh (1,217 MW / 4 h, IESO's expected storage in service at the end of 2025),
85% round trip.

**Flat level.** Primary analysis: each day's flat level is a *day-ahead forecast* of that day's mean load,
made from data available at midnight (ridge regression on the previous day's mean, the mean 7 days earlier,
day of week and that day's mean temperature and its square, fitted on the training split only). The old oracle level (the
true daily mean) is kept as a secondary analysis so the effect of removing it is visible.

**Learned swarm.** The engine's VDN agent with shared weights, as in `configs/energy.yaml`, with
`train.total_steps` = 300,000 for the multi-year runs. Checkpoints are chosen on validation return.
10 training seeds (0–9).

**Baselines, each tuned on the validation split only.** Grid search; score = spread cut (%) + 100 × mean
daily peak cut / fleet power (MW), averaged over the validation episodes
(`experiments/formal/tune_baselines.py`):

| Baseline | Settings searched |
| :-- | :-- |
| Threshold rule | band ∈ {0.25, 0.5, 1, 2} × battery power |
| Proportional rule | gain ∈ {0.5, 0.75, 1, 1.5} |
| Time-of-day rule (new) | charge 00:00–06:00; discharge window start ∈ {14, 15, 16, 17, 18, 19} h, length ∈ {3, 4, 5} h |
| MPC, 24 h horizon | forecast ∈ {same hour yesterday, ridge forecast} |
| Perfect-foresight LP/QP | none (upper bounds, not controllers) |

The ridge hourly forecast uses the load 24 h and 168 h earlier, hour of day, day of week, temperature and its
square, fitted on the training split.

H4 (oracle flat level, ERCOT) uses 5 seeds; H3 (2020 replication) uses 10, as the original run.

## 4. Hypotheses and tests

Primary metrics for the grid: **spread cut** (% reduction of the standard deviation of net load, the swarm's
training objective) and **mean daily peak cut** (MW). Secondary, reported without claims: annual peak cut,
cut over the 50 highest-load hours, battery cycles per year.

| ID | Hypothesis | Family | Pass condition |
| :-- | :-- | :-- | :-- |
| H1 | On ERCOT 2023–2024, the swarm beats the best validation-tuned baseline on both primary metrics. | F1 | Holm-adjusted p < 0.05 and positive difference on both |
| H2 | On Ontario 2024–2025, the swarm beats the best validation-tuned baseline on both primary metrics. | F2 | as H1 |
| H3 | With Open-Meteo weather instead of NSRDB, the 2020 swarm's spread cut stays within ±1.0 point of 10.8%. | – | the 95% CI of (new − 10.8) lies inside [−1, 1] |
| H4 | Removing the oracle flat level lowers the swarm's spread cut by less than it lowers the best rule's. | – | reported as an estimate with CI; no pass/fail |
| H5 | When the nearest-fire rule reads the same noisy sensors as the swarm (σ = 0.1, 0.3), the best learned swarm is still not better than the rule. | F3 | "Not better": the swarm − rule CI includes 0 or is negative |
| H6 | A rule-led gated swarm trained on large forests (48×48, 24 drones, 6 ignitions) beats the rule at 1,000 drones. | F3 | Holm-adjusted p < 0.05, positive difference |
| H7 | Each ablation of the 2020 grid swarm lowers its spread cut. | F4 | reported per ablation, Holm within F4 |

"Best baseline" for H1/H2 is the one with the highest validation score, chosen before the test is run. The
swarm must beat it; beating weaker baselines is reported but not claimed.

**Statistics (fixed).** Hierarchical bootstrap, 10,000 resamples, over training seeds and (jointly) the shared
test episodes, as in `core/swarm/stats.py`. Comparisons with a baseline are paired on the same episodes.
Two-sided α = 0.05. Holm–Bonferroni within each family F1–F4. Every table also reports unadjusted p-values.
Minimum seeds: 10 for grid main runs, 5 for every other learned method (variants that had 3 seeds get seeds
3 and 4 added, with no other change).

## 5. Wildfire

- **Fair sensors (H5).** A new baseline, "nearest-fire rule (from observations)", acts only on the drone's own
  observation vector (nearest-fire direction, payload, direction to pad, fire under the drone), so the same
  observation noise reaches it. At σ = 0 it must match the existing rule within 1 point of forest saved,
  otherwise it is fixed before any noise test is read.
- **Large-forest training (H6).** `configs/wildfire-large.yaml`: 48×48 forest, 24 drones, 6 ignitions,
  `obs_mode: local`, residual on the nearest-fire rule, confidence gate validated at 100 and 1,000 drones
  (validation fires only). 5 seeds. Tested at 6, 24, 100 and 1,000 drones on the same unseen fires as the rule.

## 6. Ablations (H7)

On the 2020 grid setup with the forecast flat level, 5 seeds each, against the full model:
(a) independent learners instead of VDN (already run; re-run with the forecast level),
(b) agent id added (removes full weight symmetry),
(c) no weather inputs, (d) no calendar inputs, (e) no swarm-average charge input,
(f) network [64] and (g) [256, 256] instead of [128, 128],
(h) per-battery reward (each battery's own contribution) instead of the team reward.

## 7. Compute budget

Estimated 1,500–2,000 GitHub Actions job-minutes in total. The job-minute estimate of each run is posted
before it starts. Models are not tuned beyond the settings listed here.

## 8. What will be reported

Every hypothesis above, pass or fail, with effect sizes and CIs, in the paper and in `results/formal/`.
Results that were not pre-registered are labelled exploratory.

## Deviations

Recorded before the first experiment run:

- 2026-12-09. The rule from observations (section 5) was checked at σ = 0 on 200 development fires (seeds
  20,000+, never used for any reported number): difference to the nearest-fire rule +0.06 points
  [−2.2, +2.3]. On 50 test fires the difference was −2.2 points; single fires vary by up to ±35 points
  because the two rules draw different random tie-breaks, so 50 fires cannot resolve 1 point. While
  building it, a first version (without the in-view tie-break) was also run once under noise on test fires;
  that version is not used.
- 2026-12-09. "Cut over the 50 highest-load hours" is computed within each monthly test episode (the 50
  highest hours of that month), since episodes are months.
- 2026-12-09, found while checking the new data, before any wave 2 run: the NSRDB weather in the first
  paper's 2020 sample (`apps/energy/data/sample/ercot_nrel_2020.csv`) is stamped in UTC while the load is
  in Central time, so its weather inputs lag the load by about 6 hours (solar radiation peaks at 18:00 in
  the file). The load itself matches the ERCOT archive exactly. Open-Meteo weather (this study) is aligned
  to local time. H3 therefore also measures what that misalignment did; the ablation base (H7) keeps the
  sample as published, so its weather ablation removes misaligned inputs.
- 2026-12-09. Tuned settings at the edge of the pre-registered grids (threshold band 2.0, proportional
  gain 0.5, time-of-day start 14:00 on ERCOT) are kept as chosen; the grids are not widened after seeing
  validation scores.
- 2026-12-09. The large-forest swarm (H6) at "6 drones" plays a 48×48 forest with 2 ignitions, because the
  forest never shrinks below its training size (`apps/wildfire/scaled_env_cfg`).

Recorded after the wave 1 results (wildfire and ablations):

- 2026-12-09. **H5 design flaw found after the run.** The residual and hybrid swarms receive the rule's
  suggested move as an input, and that suggestion is computed from the true state before sensor noise is
  added (`ResidualEnv._suggest` reads the inner environment). Under noise they therefore keep a clean copy
  of the rule, while the rule they are compared with reads noisy sensors. The H5 result as specified is
  reported unchanged (it fails), but it does not measure what it was meant to. A sensor-fair comparison of
  the learned swarms that have no rule access (DQN, imitation, MAPPO) against the rule from observations is
  added and labelled **exploratory, not pre-registered** (`results/formal/hypotheses.md`).
- 2026-12-09. H6 fails because the large-forest hybrid's best checkpoint was its imitation copy and
  validation chose an infinite gate margin, so the swarm plays the rule at every size. Reported as is.

Recorded after wave 2 and wave 3 and an independent review of the draft:

- 2026-12-09. The analysis treats metrics that a policy does not report (perfect-foresight programs have no
  daily-peak or top-50 metric) as missing instead of raising an error. No reported number changed.
- 2026-12-09. The exploratory sensor-fair comparison and the wildfire robustness rows for RL from scratch and
  MAPPO use the three seeds of the first version (their saved models); seeds 3 and 4 of those methods were
  trained for the 6-drone results table only.
- 2026-12-09. Load files are converted from hour-ending to start-of-hour stamps (`open_data.py`), not kept
  "hour ending, as published". The spring DST hour does not exist on the ERCOT clock and is not counted as
  missing.
- 2026-12-09. Secondary grid metrics are per monthly test episode: "annual peak cut" is the cut of each
  month's highest hour, and battery cycles are per month.
- 2026-12-09. Both grids' tuned time-of-day rules chose window length 5, the edge of the grid; kept.
- 2026-12-09. Added after registration, exploratory: fleet sensitivity (wave 3, no retraining), 5-seed
  CityLearn and VMAS, forecast error table (`experiments/formal/forecast_error.py`).
- 2026-12-09. Total compute 2,093 job-minutes, slightly above the 1,500-2,000 estimate.

## Addendum 1 (2026-12-15): extra round before publication

Registered before any of these runs, after an independent review of the draft. The results of H1–H7 are
known; H8–H10 address the review's main gaps. Statistics as in section 5 (hierarchical bootstrap,
10,000 resamples, two-sided p, Holm within each family).

| # | Hypothesis | Family | Pass rule |
| :-- | :-- | :-- | :-- |
| H8 | A peak-aware swarm beats the validation-best rule (time-of-day) on both primary metrics, on ERCOT 2023–2024 and on Ontario 2024–2025. | F5 (4 tests: 2 grids × 2 metrics) | per grid: Holm-adjusted p < 0.05 and positive difference on both metrics |
| H9 | With fresh training seeds (10–14), no learned swarm without rule input (DQN from scratch, MAPPO) is better than the rule from observations at sensor noise 0.1 or 0.3; the exception seen with 3 seeds (MAPPO at noise 0.3) is expected to replicate. | F6 (4 tests: 2 methods × 2 noise levels) | reported per test; "replicates" if MAPPO − rule at 0.3 has Holm p < 0.05 and is positive |
| H10 | With 25 test fires per swarm size (was 10), the 6-drone hybrid with the gate off is below the nearest-fire rule at 1,000 drones. | – | 95% CI of (gate off − rule) at 1,000 drones below 0 |

**H8 design.** Team reward = the spread reward + w × (daily peak cut / fleet MW), paid each hour as the rise
of the day's running maximum of load minus that of net load, both started at the flat level, so a day's peak
rewards sum exactly to w × the day's peak cut over the level. w ∈ {10, 50}, 5 seeds each, per grid. Checkpoints
are chosen on the validation year by the same score used to tune the rules (spread cut % + 100 × daily peak
cut / fleet MW). The weight with the higher mean best-validation score over seeds is the H8 swarm; the other is
reported descriptively. Everything else as H1/H2 (configs `configs/formal/{ercot,ontario}-peak{10,50}.yaml`).

**H9 design.** `configs/wildfire.yaml` (DQN) and the same with the MAPPO settings of the first version,
seeds 10–14, evaluated with the `wildfire` robustness scenarios on the 50 test fires; compared with the rule
from observations on the same fires and noise draws. Imitation-then-RL keeps its 5 existing seeds.

**H10 design.** Retrain `configs/wildfire-hybrid.yaml` (seeds 0–4) and run the scale study with 25 fires per
size (sizes 6, 24, 100, 1,000; noise 0, 0.1, 0.3; gate validated at 100 drones), as wave 1 otherwise. The
large-forest hybrid keeps 10 fires (its training costs ~150 job-minutes per seed).

**Compute estimate:** about 600 job-minutes (H8 ~120, H9 ~230, H10 ~250).

Addendum 1 results (wave 4, run 49614842346, 590 job-minutes): H8 fail (w=10 chosen on both grids; ERCOT
daily peak -38 MW, Holm p=0.11; Ontario -68 MW, Holm p=0.010), H9 pass (MAPPO at noise 0.3 replicates,
+24.3 points), H10 pass (gate off - rule at 1,000 drones -13.9 points). No deviations from Addendum 1.

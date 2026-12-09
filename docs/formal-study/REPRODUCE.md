# Reproducing the formal study

Everything in the paper's formal-study sections comes from files in this repository. This page says how to
check each number, from the quickest check to a full retrain.

## 1. Environment

- Python 3.11, CPU only. The reported runs used GitHub Actions `ubuntu-latest` (image ubuntu-26.04, 4 vCPU).
- Exact package versions: [`environment/requirements-formal.txt`](../../environment/requirements-formal.txt)
  plus `torch==2.15.0` (CPU build). Each run also records its own versions, git commit and wall time in
  `results/runs/<label>/seed-<k>/manifest.json`.
- Docker: `docker build -t swarm .` builds the same environment (see the [Dockerfile](../../Dockerfile)).

```bash
pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu
pip install -r environment/requirements-formal.txt
pip install -e ".[dev,hotel]"
```

## 2. Data

| File | Rows | Built by | Sources and licence |
| :-- | --: | :-- | :-- |
| `apps/energy/data/open/ercot_coast.csv` | 61,368 h (2018–2024) | `make formal-data` | ERCOT hourly load archives (public); Open-Meteo, CC BY 4.0 |
| `apps/energy/data/open/ieso_ontario.csv` | 96,432 h (2015–2025) | `make formal-data` | IESO public reports; Open-Meteo, CC BY 4.0 |
| `apps/energy/data/sample/ercot_nrel_2020.csv` | 8,784 h (2020) | first paper | ERCOT; NREL NSRDB (weather stamped in UTC, see the pre-registration) |

`make formal-verify` checks the committed files against `apps/energy/data/open/SHA256SUMS`. Rebuilding
with `make formal-data` downloads the sources again; ERCOT and Open-Meteo may revise past values, so a
rebuilt file can differ slightly from the checksum. The committed file is the one the results used.
Each dataset's `.json` file reports its row count, missing hours (none) and load range.

## 3. Quick check (minutes, no training)

```bash
make formal          # checksums, rule tuning on validation, every hypothesis test from results/runs/
make paper           # tables and PDF from results/
```

`make formal-tune` rewrites `results/formal/tuning-*.md`; the chosen settings must equal the
`env.rule_params` in `configs/formal/*.yaml`. `make formal-analyze` recomputes
`results/formal/hypotheses.md` from the per-seed, per-episode results in `results/runs/`.

## 4. Full retrain

Each hypothesis, its configs and where its results land:

| Hypothesis | Config(s) | Seeds | Results |
| :-- | :-- | --: | :-- |
| H1 ERCOT 2023–2024 | `configs/formal/ercot.yaml` | 10 | `results/formal-ercot.md` |
| H2 Ontario 2024–2025 | `configs/formal/ontario.yaml` | 10 | `results/formal-ontario.md` |
| H3 2020 with Open-Meteo | `configs/formal/energy-2020-openmeteo.yaml` | 10 | `results/formal-2020-openmeteo.md` |
| H4 oracle flat level | `configs/formal/ercot-oracle.yaml` | 5 | `results/formal-ercot-oracle.md` |
| H5 fair sensors | `configs/wildfire-residual.yaml`, `configs/wildfire-hybrid.yaml` | 5 each | `results/robustness-formal-wildfire-residual.md`, `results/runs/formal-wildfire-hybrid/seed-*/hybrid-scale.md` |
| H6 large forest | `configs/formal/wildfire-large.yaml` | 5 | `results/runs/formal-wildfire-large/seed-*/hybrid-scale.md` |
| H7 ablations | `configs/formal/energy-2020-forecast.yaml` + overrides in `experiments/queue.yaml` | 5 each | `results/formal-2020*.md` |

- **On GitHub Actions** (how the reported runs were made): put the entries in `experiments/queue.yaml`,
  set `branch:` to your branch, and start the `Experiments` workflow by hand. One job per seed; the last job
  commits the aggregated results. The two runs of the study are listed in the queue file's header.
- **Locally:** `make formal-train` (hours on a laptop). Wildfire runs: `swarm seeds --config <config>`,
  then the `post` command shown for that entry in `experiments/queue.yaml`.

Training is seeded (`seed=<k>`), but PyTorch on different CPUs can give slightly different floating-point
results, so a retrained seed matches the reported one closely, not bit for bit. The statistics account for
seed-to-seed variation.

## 5. Compute

The per-job wall times are in each run's `manifest.json` and in the Actions logs. The paper's compute table
(`results/formal/compute.md`) is generated from them.

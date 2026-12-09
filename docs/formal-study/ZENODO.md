# Publishing on Zenodo

Two records, both under Nihal's own Zenodo account:

| Record | What | Resource type | Licence | How |
| :-- | :-- | :-- | :-- | :-- |
| 1. Paper | `paper/main.pdf` (+ `arxiv.tar.gz` source) | Publication → Preprint | CC BY 4.0 | upload form, steps below |
| 2. Code and data | this repository at tag `v0.3.0` | Software | MIT | GitHub–Zenodo integration (recommended: it freezes the exact code, data and per-episode results the paper used) |

A published Zenodo record and its DOI are permanent. The metadata can be edited at any time, but its files
can be changed by you only within 45 days of publishing. Read the PDF once more before pressing **Publish**.

## 1. The paper (about 10 minutes)

1. Download the paper PDF: GitHub → Actions → **Paper** workflow → latest run on `main` → artifact `paper`
   (or `make -C paper` locally). Also build `paper/arxiv.tar.gz` with `make -C paper arxiv` if you want the
   LaTeX source attached.
2. Sign in at https://zenodo.org (GitHub or ORCID sign-in works). Header **+** → **New upload**.
3. **Files:** drag in `main.pdf` (rename it `swarm-rule-study-v2.pdf`) and, optionally, `arxiv.tar.gz`.
4. **Digital Object Identifier:** choose "No", then **Get a DOI now!** to reserve one. Copy it: it goes into
   `CITATION.cff` and the repository README afterwards.
5. **Resource type:** Publication → Preprint.
6. **Title:** When Does a Learned Swarm Beat the Rule? A Pre-Registered Study of Multi-Agent Reinforcement
   Learning for Grid Batteries and Wildfire Drones
7. **Publication date:** the day you publish. **Creators:** Nihal (Personal; add ORCID if you have one).
8. **Description:** paste the paper's abstract.
9. **Licence:** Creative Commons Attribution 4.0 International (CC BY 4.0).
10. **Keywords:** multi-agent reinforcement learning; swarm intelligence; battery storage; peak shaving;
    wildfire; drones; pre-registration; reproducibility.
11. **Related works:** "Is supplemented by" → `https://github.com/nihalunfc/swarm-intelligence` (URL), and, if
    record 2 exists, its DOI.
12. **Version:** 2 (December 2026). **Language:** English.
13. **Save draft** → **Preview** → check everything → **Publish**.

## 2. The code and data (optional, about 5 minutes)

1. Zenodo → your account menu → **GitHub** → flip the switch on for `nihalunfc/swarm-intelligence`.
2. On GitHub, create a release with tag `v0.3.0` from `main` (Releases → Draft a new release).
3. Zenodo archives the release and mints a DOI, using `.zenodo.json` for the metadata (MIT, Software).
   `.zenodo.json` takes precedence over `CITATION.cff` for this, so keep the two consistent.

## 3. After publishing

Put the DOIs into `CITATION.cff` (`doi:` under `preferred-citation`), the README and the paper's code
availability section, and add the links on nihalsulaiman.com.

# Common tasks. `make reproduce` regenerates every table in results/ from scratch on this machine
# (hours on a laptop CPU); the same jobs run on GitHub Actions via experiments/queue.yaml.

PY ?= python
SEEDS ?= 0 1 2 3 4
JOBS ?= 2

.PHONY: install test lint reproduce energy wildfire housekeeping robustness clean \
	formal-data formal-verify formal-tune formal-train formal-analyze formal paper

install:
	pip install -e ".[dev,hotel,research]"

test:
	pytest -q tests && pytest -q apps/hotel/analytics/tests

lint:
	ruff check .

energy:
	swarm seeds --config configs/energy.yaml --seeds 0 1 2 3 4 5 6 7 8 9 --jobs $(JOBS) --out runs
	swarm aggregate runs/seeds-energy-* --output results/energy

wildfire:
	for c in wildfire wildfire-imitate wildfire-residual; do \
	  swarm seeds --config configs/$$c.yaml --seeds $(SEEDS) --jobs $(JOBS) --out runs; done
	swarm aggregate runs/seeds-wildfire* --output results/wildfire-methods --compare-to wildfire

housekeeping:
	for c in hotel-housekeeping hotel-housekeeping-residual; do \
	  swarm seeds --config configs/$$c.yaml --seeds $(SEEDS) --jobs $(JOBS) --out runs; done
	swarm aggregate runs/seeds-hotel-housekeeping* --output results/hotel-housekeeping-methods \
	  --compare-to hotel-housekeeping

robustness:
	swarm robustness runs/seeds-wildfire-residual-* --output results/robustness-wildfire
	swarm robustness runs/seeds-energy-* --output results/robustness-energy
	swarm robustness runs/seeds-hotel-housekeeping-residual-* --output results/robustness-hotel-housekeeping

reproduce: energy wildfire housekeeping robustness

# ---- Formal study (docs/formal-study/REPRODUCE.md) ------------------------------------------------
FORMAL_CONFIGS = ercot ercot-oracle ontario energy-2020-forecast

formal-data:          ## rebuild the open grid datasets (needs ercot.com, reports-public.ieso.ca, open-meteo.com)
	$(PY) apps/energy/pipeline/open_data.py ercot_coast ieso_ontario

formal-verify:        ## check the committed datasets against their checksums
	cd apps/energy/data/open && sha256sum -c SHA256SUMS

formal-tune:          ## tune every grid rule on the validation split only
	for c in $(FORMAL_CONFIGS); do PYTHONPATH=core:. $(PY) experiments/formal/tune_baselines.py configs/formal/$$c.yaml; done

formal-train:         ## train every formal-study run locally (long; Actions runs the same list from queue.yaml)
	for c in ercot ontario energy-2020-openmeteo; do \
	  swarm seeds --config configs/formal/$$c.yaml --seeds 0 1 2 3 4 5 6 7 8 9 --jobs $(JOBS) --out runs; done
	swarm seeds --config configs/formal/ercot-oracle.yaml --seeds $(SEEDS) --jobs $(JOBS) --out runs
	swarm seeds --config configs/formal/energy-2020-forecast.yaml --seeds $(SEEDS) --jobs $(JOBS) --out runs

formal-analyze:       ## test every pre-registered hypothesis from results/runs/ -> results/formal/hypotheses.md
	PYTHONPATH=core:. $(PY) experiments/formal/analyze.py
	PYTHONPATH=core:. $(PY) experiments/formal/forecast_error.py

formal: formal-verify formal-tune formal-analyze

paper:
	$(MAKE) -C paper

clean:
	rm -rf runs mlruns

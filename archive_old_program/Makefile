# Tiger-Eye-AI — reproducible pipeline entrypoints.
# Windows users: run under Git Bash (the project's documented shell).

PY ?= python
CFG ?= configs/base.yaml

.PHONY: help install install-dl lint fmt type test init acquire dedup preprocess splits \
        train eval report dashboard api docker clean

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sed 's/:.*## /\t/'

install:  ## install core + dev
	$(PY) -m pip install -e ".[dev]"

install-dl:  ## install deep-learning + mri + xai + app extras
	$(PY) -m pip install -e ".[dl,mri,xai,app,lit]"

lint:  ## ruff
	ruff check src tests scripts

fmt:  ## black + ruff --fix
	black src tests scripts && ruff check --fix src tests scripts

type:  ## mypy on the strict subpackages
	mypy src/tigereye/schema src/tigereye/eval

test:  ## pytest
	pytest

init:  ## create empty metadata tables with the validated schema
	$(PY) scripts/init_metadata.py

validate:  ## validate metadata tables + split integrity
	$(PY) scripts/validate_metadata.py metadata/cases.csv metadata/images.csv

acquire:  ## harvest PMC Open Access candidate figures (licence-gated)
	$(PY) scripts/acquire_pmc.py --query-file configs/data/pmc_queries.yaml

dedup:  ## perceptual-hash dedup across all raw sources
	$(PY) scripts/dedup_images.py data/00_raw --out metadata/duplicates.csv

preprocess:  ## P2D figure pipeline
	$(PY) scripts/preprocess_2d.py --in data/00_raw --out data/02_processed/figures

splits:  ## grouped + stratified splits (leakage-checked)
	$(PY) scripts/make_splits.py --scheme grouped_cv --folds 5
	$(PY) scripts/make_splits.py --scheme site_holdout

train:  ## train one experiment: make train EXP=configs/experiment/baseline_resnet18.yaml
	$(PY) scripts/train.py --config $(EXP)

eval:  ## evaluate a run directory
	$(PY) scripts/evaluate.py --run $(RUN)

report:  ## regenerate every table and figure from released predictions
	$(PY) scripts/make_report.py --all

dashboard:  ## streamlit reader UI
	streamlit run src/tigereye/dashboard/app.py

api:  ## fastapi inference service
	uvicorn tigereye.serve.api:app --reload --port 8000

docker:
	docker build -t tigereye:latest -f deploy/Dockerfile .

clean:
	rm -rf .pytest_cache .mypy_cache .ruff_cache build dist *.egg-info

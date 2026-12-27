PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
RSCRIPT ?= Rscript

.PHONY: check reproduce prepare analyse market tables paper
check:
	$(PYTHON) tests/check_release.py

market:
	$(PYTHON) src/market.py

prepare:
	$(PYTHON) src/prepare.py
	$(PYTHON) src/spss.py

analyse: prepare
	$(RSCRIPT) --vanilla src/analysis.R
	$(PYTHON) src/validate.py
	$(PYTHON) src/figures.py

tables:
	$(PYTHON) src/tables.py

reproduce: market analyse
	$(PYTHON) src/tables.py
	$(PYTHON) tests/check_release.py

paper:
	$(PYTHON) src/paper.py

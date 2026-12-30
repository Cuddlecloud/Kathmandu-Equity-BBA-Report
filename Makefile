PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
RSCRIPT ?= Rscript
SURVEY ?= data/raw/private/Untitled form.csv

.PHONY: check reproduce prepare analyse market tables paper article audit bba campus
check:
	$(PYTHON) tests/check_release.py
	$(PYTHON) tests/check_audit.py
	$(PYTHON) tests/check_bba.py

bba: prepare
	$(RSCRIPT) --vanilla src/bba.R
	$(PYTHON) src/tables.py
	$(PYTHON) tests/check_bba.py

market:
	$(PYTHON) src/market.py

prepare:
	$(PYTHON) src/prepare.py --survey "$(SURVEY)"
	$(PYTHON) src/score_article.py

audit: prepare
	$(PYTHON) src/tables.py
	$(PYTHON) tests/check_audit.py

analyse: prepare
	$(RSCRIPT) --vanilla src/analysis.R
	$(PYTHON) src/validate.py
	$(PYTHON) src/figures.py

tables:
	$(PYTHON) src/tables.py

reproduce: market analyse bba
	$(PYTHON) src/tables.py
	$(PYTHON) tests/check_release.py
	$(PYTHON) tests/check_audit.py
	$(PYTHON) tests/check_bba.py

paper:
	$(PYTHON) src/report.py

campus:
	$(PYTHON) src/report.py --campus

article:
	$(PYTHON) src/paper.py

PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
RSCRIPT ?= Rscript
SURVEY ?= data/raw/private/Untitled form.csv

.PHONY: check reproduce prepare analyse market tables paper article audit
check:
	$(PYTHON) tests/check_release.py
	$(PYTHON) tests/check_audit.py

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

reproduce: market analyse
	$(PYTHON) src/tables.py
	$(PYTHON) tests/check_release.py
	$(PYTHON) tests/check_audit.py

paper:
	$(PYTHON) src/report.py

article:
	$(PYTHON) src/paper.py

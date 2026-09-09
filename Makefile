.PHONY: test check run
PYTHON ?= python

test:
	$(PYTHON) -m unittest discover -s tests -v

check: test
	$(PYTHON) -m compileall -q src tests

run:
	$(PYTHON) -m poly_trader

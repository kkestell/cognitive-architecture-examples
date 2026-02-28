DEMOS = $(basename $(notdir $(filter-out examples/helpers.py examples/__init__.py,$(wildcard examples/*.py))))

.PHONY: all $(DEMOS)

all: $(DEMOS)

$(DEMOS):
	@echo "\n========== $@ =========="
	uv run python -m examples.$@

format:
	.venv/bin/black -l 100 --unstable --preview .

check:
	.venv/bin/ruff check --fix .

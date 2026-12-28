CONFIG = config.json
UV = $(HOME)/.local/bin/uv

install:
	$(UV) sync ||  (python3 -m pip install --user uv && $(UV) sync)

run:
	$(UV) run python pac-man.py $(CONFIG)

debug:
	$(UV) run python -m pdb pac-man.py $(CONFIG)

package:
	$(UV) run pyinstaller --noconfirm pac-man.spec
	cp $(CONFIG) packaging/run.sh packaging/README.txt dist/pac-man/
	tar -czf pac-man-linux.tar.gz -C dist pac-man

lint:
	$(UV) run flake8 .
	$(UV) run mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	$(UV) run flake8 .
	$(UV) run mypy . --strict

clean:
	rm -rf __pycache__ .mypy_cache build dist .pytest_cache
	find . -type d -name __pycache__ -prune -exec rm -rf {} +

.PHONY: install run debug lint lint-strict clean package
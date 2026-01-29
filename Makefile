.PHONY: install project lint build publish package-install clean

install:
	poetry install

project:
	poetry run project

lint:
	poetry run ruff check .

build:
	poetry build

publish:
	poetry publish --dry-run

package-install:
	pip install dist/*.whl

clean:
	rm -rf dist/ build/ *.egg-info/
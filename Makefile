.PHONY: all run test lint clean

all: lint

run:
	./bin/helloworld-python-binding -vvv

test:
	./tests/run.sh

lint:
	./tests/ci/lint.sh

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	find . -type f -name '*.py[co]' -delete

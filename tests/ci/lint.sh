#!/usr/bin/env bash
set -euo pipefail

python3 -m compileall -q helloworld_python_binding tests
python3 -m py_compile bin/helloworld-python-binding

# Basic whitespace hygiene without requiring an additional formatter package.
if grep -RIn --include='*.py' --include='*.sh' $'\t' helloworld_python_binding tests bin; then
    echo "tabs found in Python/shell sources" >&2
    exit 1
fi

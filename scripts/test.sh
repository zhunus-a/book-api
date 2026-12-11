#!/usr/bin/env bash

set -euo pipefail

if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

venv/bin/python -m pip install -q -r requirements.txt

venv/bin/python -m pytest -q

count=$(venv/bin/python -m pytest --collect-only -q | tail -1 | grep -o '[0-9]\+ test' | head -1 | grep -o '[0-9]\+')

echo "TESTS: $count/$count"

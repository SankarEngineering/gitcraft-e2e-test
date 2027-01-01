#!/bin/sh
# Runs GitCraft's tests on this computer. Add a stage name to run only that stage.
set -e
cd "$(dirname "$0")"
curl -fsSL https://raw.githubusercontent.com/SankarEngineering/gitcraft/v1/challenges/redis/tests/test.py -o .gitcraft-test.py
exec python3 .gitcraft-test.py "$@"

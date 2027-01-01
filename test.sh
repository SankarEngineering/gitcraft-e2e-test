#!/bin/sh
# Runs GitCraft's tests on this computer. Add a stage name to run only that stage.
set -e
cd "$(dirname "$0")"
mkdir -p .gitcraft
for file in harness.py shell/tests/test.py; do
  curl -fsSL "https://raw.githubusercontent.com/SankarEngineering/gitcraft/v1/challenges/$file" -o ".gitcraft/$(basename "$file")"
done
exec python3 .gitcraft/test.py "$@"

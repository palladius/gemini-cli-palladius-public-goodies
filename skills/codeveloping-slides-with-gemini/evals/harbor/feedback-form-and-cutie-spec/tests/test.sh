#!/usr/bin/env bash
set -u

mkdir -p /logs/verifier

if command -v uvx >/dev/null 2>&1; then
  uvx --with pytest==8.4.1 --with pytest-json-ctrf==0.3.5 \
    pytest --ctrf /logs/verifier/ctrf.json /tests/test_state.py -rA
  STATUS=$?
elif command -v pytest >/dev/null 2>&1; then
  pytest /tests/test_state.py -rA
  STATUS=$?
else
  apt-get update && apt-get install -y curl
  curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh
  # shellcheck disable=SC1091
  source "$HOME/.local/bin/env"
  uvx --with pytest==8.4.1 --with pytest-json-ctrf==0.3.5 \
    pytest --ctrf /logs/verifier/ctrf.json /tests/test_state.py -rA
  STATUS=$?
fi

if [ "$STATUS" -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi
exit "$STATUS"

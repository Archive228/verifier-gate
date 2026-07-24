#!/usr/bin/env bash
# One command. No install, no API key, no network.
#   ./run.sh              offline demo (scripted generator)
#   ./run.sh --claude     real generation (needs ANTHROPIC_API_KEY + pip install anthropic)
set -euo pipefail
cd "$(dirname "$0")"
exec python3 -m src.demo "$@"

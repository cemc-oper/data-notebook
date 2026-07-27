#!/usr/bin/env bash
# DEPRECATED: use `data-notebook build` directly.
set -euo pipefail

cd "$(dirname "$0")/.."
exec uv run data-notebook build "$@"

#!/usr/bin/env bash
set -eu
script="$(dirname "$0")/$(basename "$0" .sh).py"
if command -v uv >/dev/null; then
    exec uv run --no-project --python '>=3.12' python -X utf8 "$script" "$@"
fi
exec python3 -X utf8 "$script" "$@"

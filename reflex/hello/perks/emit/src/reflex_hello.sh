#!/usr/bin/env bash
# reflex_hello — porter: runs the Python core (reflex_hello.py), which reads its inputs from the environment.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$HERE/reflex_hello.py"

#!/usr/bin/env bash
# reflex_review — porter: runs the Python core (reflex_review.py), which reads its inputs from the environment.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$HERE/reflex_review.py"

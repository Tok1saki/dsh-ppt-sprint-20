#!/usr/bin/env bash
# Optional Bash wrapper. Windows should call scripts/validate_skill.py directly.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$SCRIPT_DIR/validate_skill.py" "$@"

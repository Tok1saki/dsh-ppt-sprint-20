#!/usr/bin/env bash
# Optional Bash wrapper. Windows should call scripts/install.py directly.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$SCRIPT_DIR/install.py" "$@"

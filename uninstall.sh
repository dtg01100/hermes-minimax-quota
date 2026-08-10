#!/usr/bin/env bash
set -euo pipefail

HERMES_HOME="${HERMES_HOME:-$HOME/.hermes}"
PLUGIN_ID="minimax-quota"

if command -v hermes >/dev/null 2>&1; then
  hermes plugins disable "$PLUGIN_ID" 2>/dev/null || true
fi

rm -rf -- "$HERMES_HOME/desktop-plugins/$PLUGIN_ID" "$HERMES_HOME/plugins/$PLUGIN_ID"
echo "Removed MiniMax Quota. Restart Hermes Desktop."

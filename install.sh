#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HERMES_HOME="${HERMES_HOME:-$HOME/.hermes}"
PLUGIN_ID="minimax-quota"

command -v hermes >/dev/null 2>&1 || {
  echo "error: hermes is not installed or not on PATH" >&2
  exit 1
}

install -d "$HERMES_HOME/desktop-plugins/$PLUGIN_ID"
install -m 0644 "$ROOT/desktop-plugin/plugin.js" "$HERMES_HOME/desktop-plugins/$PLUGIN_ID/plugin.js"

install -d "$HERMES_HOME/plugins/$PLUGIN_ID/dashboard"
install -m 0644 "$ROOT/backend/plugin.yaml" "$HERMES_HOME/plugins/$PLUGIN_ID/plugin.yaml"
install -m 0644 "$ROOT/backend/__init__.py" "$HERMES_HOME/plugins/$PLUGIN_ID/__init__.py"
install -m 0644 "$ROOT/backend/dashboard/manifest.json" "$HERMES_HOME/plugins/$PLUGIN_ID/dashboard/manifest.json"
install -m 0644 "$ROOT/backend/dashboard/plugin_api.py" "$HERMES_HOME/plugins/$PLUGIN_ID/dashboard/plugin_api.py"

hermes plugins enable "$PLUGIN_ID" --no-allow-tool-override

cat <<EOF
Installed MiniMax Quota under:
  $HERMES_HOME/desktop-plugins/$PLUGIN_ID
  $HERMES_HOME/plugins/$PLUGIN_ID

Fully restart Hermes Desktop, then run "Reload desktop plugins" if needed.
EOF

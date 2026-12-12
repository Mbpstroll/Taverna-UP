#!/usr/bin/env bash
# Remove o Taverna UP. Os dados (taverna.db) só são apagados se você passar --apagar-dados.
set -euo pipefail
BASE="${XDG_DATA_HOME:-$HOME/.local/share}/taverna-up"
rm -rf "$BASE/app" "$BASE/venv"
rm -f "$HOME/.local/bin/taverna-up"
rm -f "${XDG_DATA_HOME:-$HOME/.local/share}/applications/taverna-up.desktop"
rm -f "${XDG_CONFIG_HOME:-$HOME/.config}/autostart/taverna-up-avisos.desktop"
if [ "${1:-}" = "--apagar-dados" ]; then
    rm -rf "$BASE"
    echo "Taverna UP e dados removidos."
else
    echo "Taverna UP removido. Seus dados continuam em $BASE/taverna.db"
fi

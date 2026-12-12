#!/usr/bin/env bash
# Instala o Taverna UP pro usuário atual (sem sudo).
# Os dados ficam em ~/.local/share/taverna-up/taverna.db e não são apagados ao reinstalar.
set -euo pipefail

ORIGEM="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE="${XDG_DATA_HOME:-$HOME/.local/share}/taverna-up"
APP="$BASE/app"
VENV="$BASE/venv"
BIN="$HOME/.local/bin"
APPS="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
AUTOSTART="${XDG_CONFIG_HOME:-$HOME/.config}/autostart"

echo "== Taverna UP: instalando =="

# Python com PySide6: usa o do sistema se já tiver (ex: o mesmo do Level UP), senão cria um venv
PY=""
if python3 -c "import PySide6, sys; v=tuple(int(x) for x in PySide6.__version__.split('.')[:2]); sys.exit(0 if v>=(6,5) else 1)" 2>/dev/null; then
    PY="$(command -v python3)"
    echo "PySide6 já instalado no sistema, vou usar ele."
else
    if [ ! -x "$VENV/bin/python" ]; then
        echo "Criando ambiente Python em $VENV ..."
        if ! python3 -m venv "$VENV" 2>/dev/null; then
            echo
            echo "Falta o pacote python3-venv. Rode:"
            echo "    sudo apt install python3-venv"
            echo "e depois rode este instalador de novo."
            exit 1
        fi
    fi
    echo "Instalando PySide6 (só na primeira vez, pode demorar uns minutos) ..."
    "$VENV/bin/pip" install --upgrade pip >/dev/null
    "$VENV/bin/pip" install "PySide6>=6.5"
    PY="$VENV/bin/python"
fi

# Copia o app (substitui a versão anterior, mantém os dados)
mkdir -p "$BASE"
rm -rf "$APP"
mkdir -p "$APP"
cp -r "$ORIGEM/main.py" "$ORIGEM/taverna" "$ORIGEM/qml" "$ORIGEM/assets" "$ORIGEM/VERSION" "$APP/"
find "$APP" -name "__pycache__" -type d -prune -exec rm -rf {} +

# Comando "taverna-up"
mkdir -p "$BIN"
cat > "$BIN/taverna-up" <<SCRIPT
#!/usr/bin/env bash
exec "$PY" "$APP/main.py" "\$@"
SCRIPT
chmod +x "$BIN/taverna-up"

# Atalho no menu
mkdir -p "$APPS"
cat > "$APPS/taverna-up.desktop" <<DESK
[Desktop Entry]
Type=Application
Name=Taverna UP
Comment=Estoque de casa e receitas
Exec=$BIN/taverna-up
Icon=$APP/assets/icon.png
Terminal=false
Categories=Utility;
StartupWMClass=taverna-up
DESK

# Aviso ao ligar o PC
mkdir -p "$AUTOSTART"
cat > "$AUTOSTART/taverna-up-avisos.desktop" <<DESK
[Desktop Entry]
Type=Application
Name=Taverna UP (avisos)
Comment=Mostra o que está vencido ou vencendo
Exec=$BIN/taverna-up --avisar
Icon=$APP/assets/icon.png
Terminal=false
X-GNOME-Autostart-enabled=true
X-GNOME-Autostart-Delay=20
DESK

command -v update-desktop-database >/dev/null && update-desktop-database "$APPS" >/dev/null 2>&1 || true

echo
echo "Pronto! Taverna UP v$(cat "$ORIGEM/VERSION") instalado."
echo "Abra pelo menu (Taverna UP) ou rode: taverna-up"
echo "Pra testar o aviso de vencimento agora: taverna-up --avisar"

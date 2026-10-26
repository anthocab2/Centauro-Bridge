#!/usr/bin/env bash
# Foreground desktop start from Windows. Never reads or writes user secrets.
set -euo pipefail
if [[ $# -ne 1 ]]; then
    echo "Uso interno: falta LOCALAPPDATA de Windows."
    exit 2
fi
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
PYTHON="$ROOT/.venv/bin/python"
if [[ ! -x "$PYTHON" ]]; then
    echo "No existe el entorno Python de WSL en este proyecto."
    echo "Abra Ubuntu, prepare las dependencias de este checkout y vuelva a iniciar."
    exit 2
fi
if ! command -v wslpath >/dev/null 2>&1; then
    echo "Este lanzador requiere WSL con wslpath."
    exit 2
fi
STATE_DIR="$(wslpath -u "$1")/CentauroBridge"
mkdir -p "$STATE_DIR"
# Start no second copy on a busy port; never kill another process.
if ! "$PYTHON" - <<'PYCHECK'
import socket
with socket.socket() as sock:
    # Match Streamlit's Linux binding: TIME_WAIT after a clean stop is not
    # another listening server. A live listener still rejects this bind.
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        sock.bind(("127.0.0.1", 8504))
    except OSError:
        raise SystemExit(2)
PYCHECK
then
    echo "El puerto 8504 esta ocupado. Abra o cierre la instancia existente de forma manual."
    exit 2
fi
# Open the Windows browser only after the actual Streamlit health endpoint is ready.
# This helper times out and never initiates a job or touches credentials.
"$PYTHON" "$ROOT/scripts/abrir_navegador.py" &
exec "$PYTHON" -B "$ROOT/scripts/start_dashboard.py" --port 8504 --state-dir "$STATE_DIR"

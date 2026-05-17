#!/data/data/com.termux/files/usr/bin/bash
set -e

# SubTranslate one-tap launcher for Termux
# - Detects the project folder automatically when possible
# - Creates the virtual environment if missing
# - Installs dependencies if needed
# - Starts the server in the background and opens the browser

ACTION="${1:-start}"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR=""
VENV_DIR="$HOME/.subtranslate/venv"

for candidate in \
  "$SCRIPT_DIR" \
  "$HOME/ST" \
  "$HOME/storage/shared/ST" \
  "$HOME/storage/shared/ST" \
  "$HOME/../storage/shared/ST"; do
  if [[ -f "$candidate/local_translator_server.py" ]]; then
    PROJECT_DIR="$candidate"
    break
  fi
done

if [[ -z "$PROJECT_DIR" ]]; then
  echo "[ERROR] No pude localizar el proyecto."
  echo "Pon este script dentro de la carpeta del proyecto o ajusta la ruta manualmente."
  exit 1
fi

cd "$PROJECT_DIR"

mkdir -p "$HOME/.subtranslate"

LOG_FILE="$PROJECT_DIR/subtranslate_termux.log"
PID_FILE="$PROJECT_DIR/subtranslate_termux.pid"

if [[ "$ACTION" == "stop" ]]; then
  if [[ -f "$PID_FILE" ]]; then
    PID="$(cat "$PID_FILE")"
    if kill -0 "$PID" 2>/dev/null; then
      echo "[INFO] Deteniendo servidor $PID..."
      kill "$PID"
      sleep 1
    fi
    rm -f "$PID_FILE"
  fi

  pkill -f "local_translator_server.py" 2>/dev/null || true
  echo "[OK] Servidor detenido"
  exit 0
fi

if [[ ! -d "$VENV_DIR" ]]; then
  echo "[INFO] Creando entorno virtual en almacenamiento interno..."
  python -m venv --copies "$VENV_DIR"
fi

source "$VENV_DIR/bin/activate"

echo "[INFO] Instalando/validando dependencias..."
python -m pip install --upgrade pip >/dev/null
python -m pip install --upgrade flask flask-cors googletrans requests >/dev/null

if [[ ! -f "local_translator_server.py" ]]; then
  echo "[ERROR] No encuentro local_translator_server.py en $PROJECT_DIR"
  exit 1
fi

if [[ -f "$PID_FILE" ]] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
  echo "[INFO] El servidor ya estaba corriendo. Abriendo navegador..."
else
  echo "[INFO] Iniciando servidor en segundo plano..."
  nohup "$VENV_DIR/bin/python" local_translator_server.py > "$LOG_FILE" 2>&1 &
  echo $! > "$PID_FILE"
  sleep 1
fi

echo "============================================================"
echo "  SUBTRANSLATE - TERMUX QUICK START"
echo "============================================================"
echo "Proyecto: $PROJECT_DIR"
echo "URL: http://127.0.0.1:5000/"
echo "API: http://127.0.0.1:5000/translate"
echo "Log: $LOG_FILE"
echo "Detener: bash $(basename "$0") stop"
echo "============================================================"

if command -v termux-open-url >/dev/null 2>&1; then
  termux-open-url "http://127.0.0.1:5000/"
else
  echo "[INFO] Abre manualmente: http://127.0.0.1:5000/"
fi

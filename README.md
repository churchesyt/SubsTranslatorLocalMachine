# SubsTranslatorLocalMachine

Pequeña app local para traducir subtítulos desde el navegador usando un servidor Python local.

## Contenido
- `local_translator_server.py` — servidor Flask local
- `subtitle-translator-api.html` — interfaz cliente (PWA-compatible)
- `server.sh` — lanzador para Termux (start/stop, crea venv en `$HOME/.subtranslate`)
- `subtranslate` — wrapper útil para instalar en `$PREFIX/bin`

## Requisitos
- Python 3.8+
- pip

## Instalación (Linux / Termux)

1. Coloca el repo en tu dispositivo Termux o abre la carpeta del proyecto.
2. Ejecuta para iniciar servidor (crea venv si hace falta):

```bash
bash server.sh
```

3. Para detener:

```bash
bash server.sh stop
```

4. Para instalar el wrapper `subtranslate` globalmente (opcional):

```bash
# desde la carpeta del proyecto
cp subtranslate $PREFIX/bin/subtranslate
chmod +x $PREFIX/bin/subtranslate
# ahora puedes usar
subtranslate
subtranslate stop
```

## Uso (Windows / Desktop)

1. Crea un entorno virtual y actívalo:

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python local_translator_server.py
```

2. Abre `subtitle-translator-api.html` en tu navegador y apunta al servidor `http://127.0.0.1:5000/`.

## Notas
- No subas el entorno virtual (`venv/`).
- `server.sh` tiene un shebang pensado para Termux: `/data/data/com.termux/files/usr/bin/bash`.
- `googletrans` usa endpoints públicos y puede dejar de funcionar si Google cambia su API; incluye troubleshooting en el issue tracker.

## Licencia
Añade aquí la licencia que prefieras (MIT, Apache, etc.).
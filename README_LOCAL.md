# SubTranslate — Traductor Local sin Nube

## 🚀 Opción 1: Modo Local (Recomendado para Windows sin GPU)

### Requisitos

- Python 3.7 o superior instalado y en PATH
- Conexión a internet la primera vez (para descargar modelos de traducción)

### Paso 1: Instalar Python

Descarga Python desde: https://www.python.org/downloads/
**Importante:** Marca la opción "Add Python to PATH" durante la instalación.

### Paso 2: Lanzar el servidor

Haz doble clic en `start_translator.bat` en esta carpeta.

**Primera vez:** Puede tardar 30-60 segundos mientras descarga e instala dependencias (googletrans, flask, flask-cors).

Verás algo como:

```
============================================================
  LOCAL TRANSLATION SERVER LAUNCHER
============================================================

[OK] Python encontrado
Python 3.14.3
Activando entorno virtual...

Instalando dependencias...
[OK] Todas las dependencias listas

============================================================
  SERVIDOR ACTIVO
============================================================

URL: http://localhost:5000/translate
Presiona CTRL+C para detener

✓ googletrans X.X.X loaded
🚀 Starting at http://localhost:5000
📝 Endpoint: POST http://localhost:5000/translate
🔗 Health check: GET http://localhost:5000/health
```

**El servidor estará listo en `http://localhost:5000/translate`**

⚠️ **IMPORTANTE:** No cierres esta ventana. El servidor debe estar corriendo mientras usas SubTranslate.

### Paso 3: Usar SubTranslate

1. Abre `subtitle-translator-api.html` en el navegador
2. En la sección "⚙ Configuración":
   - **Motor de traducción:** Selecciona "Local CPU (LibreTranslate/Argos)"
   - **Endpoint local:** Verifica que sea `http://localhost:5000/translate`
3. Añade tus archivos .ass, .srt, etc.
4. Haz clic en "✨ Traducir todos"

### Android / Termux

Si quieres usarlo en Android sin dejarlo corriendo todo el tiempo:

1. Abre Termux solo cuando vayas a traducir.
2. En la carpeta del proyecto, ejecuta el lanzador de un toque:
   ```
   bash start_android_termux.sh
   ```
3. El script levanta el servidor en segundo plano y abre el navegador automáticamente.
4. Si no se abre solo, entra a:
   ```
   http://127.0.0.1:5000/
   ```
5. En la app, usa el motor local y el endpoint `http://127.0.0.1:5000/translate`.

**Para detenerlo:**

```bash
pkill -f local_translator_server.py
```

**Para ahorrar batería:**

- No uses arranque automático si no lo necesitas.
- Abre Termux solo cuando vas a traducir y ciérralo al terminar.
- Si quieres un acceso rápido, puedes poner el script `start_android_termux.sh` como acceso directo en tu gestor de archivos o escritorio de Termux.

### Ventajas del modo local:

✅ **Sin cuota** — Traduce ilimitado mientras esté corriendo el servidor
✅ **Privado** — Los subtítulos nunca salen de tu PC
✅ **Rápido** — No depende de latencia de internet (está todo local)
✅ **Gratis** — Sin coste de API

### Desventajas:

⚠️ Calidad de traducción algo menor que Gemini (usa Google Translate libre)
⚠️ Necesita Python instalado
⚠️ El servidor ocupa recursos mientras esté corriendo

---

## 🌐 Opción 2: Gemini en Nube

1. Obtén una API Key en: https://aistudio.google.com/apikey
2. En SubTranslate, selecciona "Gemini (nube)"
3. Pega tu API Key
4. Traduce

**Límites:** 250 peticiones/día gratis, 10 peticiones/minuto

---

## 🛠️ Troubleshooting

### "Failed to fetch" en el navegador

**Causa:** El servidor no está corriendo o no responde.

**Solución:**

1. Verifica que `start_translator.bat` está abierto y muestra "🚀 Starting at http://localhost:5000"
2. Abre en el navegador: http://localhost:5000/health
   - Si ves `{"status": "ok", "engine": "googletrans"}`, el servidor está bien
   - Si sale error, el servidor no está corriendo
3. Cierra la ventana `start_translator.bat` y vuelve a ejecutarla
4. Asegúrate de que el endpoint en SubTranslate sea exactamente `http://localhost:5000/translate`

### "Python no encontrado"

- Reinstala Python desde https://www.python.org/downloads/
- Marca "Add Python to PATH"
- Reinicia la terminal/CMD

### El servidor no traduce

- Abre en el navegador: http://localhost:5000/health
- Deberías ver: `{"status": "ok", "engine": "googletrans"}`
- Si ves error 500, revisa la ventana del servidor para mensajes de error

### "Module not found: googletrans" o "Error: googletrans not installed"

**Solución automática (recomendado):**

- El script `start_translator.bat` ahora maneja esto automáticamente
- Solo asegúrate de tener Python instalado y PATH configurado

**Si sigue sin funcionar:**

1. Abre CMD (Cmd + R, escribe `cmd`, Enter)
2. Copia y pega esto:
   ```
   pip install --force-reinstall --no-cache-dir googletrans flask requests
   ```
3. Vuelve a ejecutar `start_translator.bat`

**Última opción (nuclear):**

- Elimina la carpeta `venv` (si existe) en tu carpeta de proyecto
- Ejecuta `start_translator.bat` nuevamente (creará un venv limpio)

---

## 📋 Archivos

- `subtitle-translator-api.html` — Tu traductor de subtítulos
- `local_translator_server.py` — Servidor de traducción local
- `start_translator.bat` — Lanzador automático (Windows)
- `start_android_termux.sh` — Lanzador rápido para Android/Termux
- `install_deps.py` — Instalador robusto de dependencias
- `requirements.txt` — Lista de dependencias Python
- `README_LOCAL.md` — Este archivo

---

## 💡 Recomendación

Para la mayoría de usuarios en Windows sin GPU:

1. Instala Python una vez
2. Usa `start_translator.bat` cada vez que quieras traducir
3. La primera vez puede ser lenta (descarga el modelo), pero mejora después

¡Listo! 🎉

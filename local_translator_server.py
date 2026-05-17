#!/usr/bin/env python3
"""
Local Translation Server — Compatible with LibreTranslate API
Uses Google Translate (via googletrans) for fast CPU-based translation
No GPU needed, no API key needed, runs locally at http://localhost:5000
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import logging
import asyncio
import re
from pathlib import Path

try:
    from googletrans import Translator
    import googletrans
    print(f"✓ googletrans {googletrans.__version__} loaded")
except ImportError as e:
    print(f"❌ Error: googletrans not installed")
    print(f"Details: {e}")
    print(f"Install with: pip install --upgrade --force-reinstall googletrans requests")
    exit(1)

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent
# Enable CORS for browser requests from file:// and http://localhost
CORS(
    app,
    resources={
        r"/translate": {"origins": ["*"]},
        r"/translate-batch": {"origins": ["*"]},
        r"/health": {"origins": ["*"]},
        r"/languages": {"origins": ["*"]},
    },
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TRANSLATE_TIMEOUT_SECONDS = 20
PLACEHOLDER_PREFIX = "[[SUBTRANSLATE_TOKEN_"
PLACEHOLDER_SUFFIX = "]]"

# Language code mappings
LANGUAGE_MAP = {
    "es": "es",
    "en": "en",
    "pt": "pt",
    "fr": "fr",
    "de": "de",
    "it": "it",
    "ja": "ja",
    "ko": "ko",
    "zh": "zh-CN",
    "ru": "ru",
}

# Event loop for async operations
def get_event_loop():
    """Get or create event loop for the current thread"""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            raise RuntimeError("Event loop is closed")
        return loop
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        return loop


def normalize_subtitle_text(text):
    """Keep subtitle formatting readable for the translator."""
    if not text:
        return ""

    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    normalized = re.sub(r"[ \t]+", " ", normalized)
    return normalized.strip()


def protect_formatting_tokens(text):
    """Replace ASS tags and subtitle control codes with translation-safe placeholders."""
    placeholders = []

    def replace_match(match):
        placeholders.append(match.group(0))
        return f"{PLACEHOLDER_PREFIX}{len(placeholders) - 1}{PLACEHOLDER_SUFFIX}"

    protected = re.sub(r"(\{[^}]+\}|\\N|\\n|\\h|\n)", replace_match, text)
    return protected, placeholders


def restore_formatting_tokens(text, placeholders):
    """Restore ASS tags and subtitle control codes after translation."""
    restored = text
    for index, original in enumerate(placeholders):
        token = f"{PLACEHOLDER_PREFIX}{index}{PLACEHOLDER_SUFFIX}"
        restored = restored.replace(token, original)
    return restored


def clean_translated_text(text):
    """Normalize translator output without destroying ASS control codes."""
    if not text:
        return ""

    cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
    return cleaned.strip()


async def translate_text_async(text, source_lang, target_lang):
    """Translate a single text block using a fresh googletrans client."""
    translator = Translator()
    result = await translator.translate(text, src=source_lang, dest=target_lang)
    return result["text"] if isinstance(result, dict) else result.text


async def translate_texts_async(texts, source_lang, target_lang):
    """Translate multiple text blocks in one googletrans request."""
    translator = Translator()
    result = await translator.translate(texts, src=source_lang, dest=target_lang)
    if isinstance(result, list):
        return [item["text"] if isinstance(item, dict) else item.text for item in result]
    return [result["text"] if isinstance(result, dict) else result.text]


async def translate_preserving_format_async(text, source_lang, target_lang):
    """Translate one block while preserving ASS formatting tokens."""
    protected_text, placeholders = protect_formatting_tokens(normalize_subtitle_text(text))
    translated_text = await translate_text_async(protected_text, source_lang, target_lang)
    return restore_formatting_tokens(clean_translated_text(translated_text), placeholders)


@app.route("/translate", methods=["POST"])
def translate():
    """LibreTranslate-compatible endpoint"""
    try:
        data = request.get_json()
        text = data.get("q", "").strip()
        source_lang = data.get("source", "auto")
        target_lang = data.get("target", "es")

        if not text:
            return jsonify({"translatedText": ""}), 200

        if source_lang == "auto":
            source_lang = "auto"
        else:
            source_lang = LANGUAGE_MAP.get(source_lang, source_lang)

        target_lang = LANGUAGE_MAP.get(target_lang, target_lang)

        logger.info(f"Translating ({source_lang} → {target_lang}): {text[:50]}...")

        loop = get_event_loop()
        translated_text = loop.run_until_complete(
            asyncio.wait_for(
                translate_preserving_format_async(text, source_lang, target_lang),
                timeout=TRANSLATE_TIMEOUT_SECONDS,
            )
        )

        return jsonify({"translatedText": translated_text}), 200

    except asyncio.TimeoutError:
        logger.error("Translation timed out")
        return jsonify({"error": "Translation timed out"}), 504
    except Exception as e:
        logger.error(f"Translation error: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route("/translate-batch", methods=["POST"])
def translate_batch():
    """Translate a batch of subtitle blocks in a single request."""
    try:
        data = request.get_json() or {}
        texts = data.get("q", [])
        source_lang = data.get("source", "auto")
        target_lang = data.get("target", "es")

        if not isinstance(texts, list):
            return jsonify({"error": "q must be an array of strings"}), 400

        if not texts:
            return jsonify({"translatedTexts": []}), 200

        normalized_texts = [str(text) for text in texts]
        if source_lang == "auto":
            source_lang = "auto"
        else:
            source_lang = LANGUAGE_MAP.get(source_lang, source_lang)

        target_lang = LANGUAGE_MAP.get(target_lang, target_lang)

        logger.info(
            f"Translating batch ({source_lang} → {target_lang}): {len(normalized_texts)} block(s)..."
        )

        protected_blocks = [protect_formatting_tokens(normalize_subtitle_text(text)) for text in normalized_texts]
        protected_texts = [item[0] for item in protected_blocks]
        placeholders_by_block = [item[1] for item in protected_blocks]

        loop = get_event_loop()
        translated_texts = loop.run_until_complete(
            asyncio.wait_for(
                translate_texts_async(
                    protected_texts,
                    source_lang,
                    target_lang,
                ),
                timeout=TRANSLATE_TIMEOUT_SECONDS * max(1, len(normalized_texts) // 3),
            )
        )

        translated_texts = [
            restore_formatting_tokens(
                clean_translated_text(translated_texts[index]),
                placeholders_by_block[index],
            )
            for index in range(len(normalized_texts))
        ]

        return jsonify({"translatedTexts": translated_texts}), 200

    except asyncio.TimeoutError:
        logger.error("Batch translation timed out")
        return jsonify({"error": "Translation timed out"}), 504
    except Exception as e:
        logger.error(f"Batch translation error: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route("/languages", methods=["GET"])
def languages():
    """Return supported languages"""
    return (
        jsonify(
            {
                "languages": {
                    "es": "Spanish",
                    "en": "English",
                    "pt": "Portuguese",
                    "fr": "French",
                    "de": "German",
                    "it": "Italian",
                    "ja": "Japanese",
                    "ko": "Korean",
                    "zh": "Chinese",
                    "ru": "Russian",
                }
            }
        ),
        200,
    )


@app.route("/health", methods=["GET"])
def health():
    """Health check"""
    return jsonify({"status": "ok", "engine": "googletrans"}), 200


@app.route("/")
def app_shell():
    """Serve the web app from the same origin for Android/PWA usage."""
    return send_from_directory(BASE_DIR, "subtitle-translator-api.html")


@app.route("/<path:filename>")
def static_files(filename):
    """Serve PWA assets and local files from the project directory."""
    if filename in {
        "subtitle-translator-api.html",
        "manifest.webmanifest",
        "sw.js",
        "icon-192.svg",
        "icon-512.svg",
    }:
        return send_from_directory(BASE_DIR, filename)
    return jsonify({"error": "Not found"}), 404


if __name__ == "__main__":
    print("=" * 60)
    print("Local Translation Server")
    print("=" * 60)
    print("🚀 Starting at http://localhost:5000")
    print("📝 Endpoint: POST http://localhost:5000/translate")
    print("🔗 Health check: GET http://localhost:5000/health")
    print("=" * 60)
    print("\nUsage in SubTranslate:")
    print("1. Select 'Local CPU (LibreTranslate/Argos)' as engine")
    print("2. Endpoint: http://localhost:5000/translate")
    print("3. Click 'Traducir todos'")
    print("=" * 60)

    app.run(host="127.0.0.1", port=5000, debug=False, threaded=True)

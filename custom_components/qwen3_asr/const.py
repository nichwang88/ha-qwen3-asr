"""Constants for the Qwen3-ASR STT integration."""
from homeassistant.const import CONF_HOST, CONF_PORT

DOMAIN = "qwen3_asr"

# Default values
DEFAULT_HOST = "localhost"
DEFAULT_PORT = 7862
DEFAULT_MODEL = "0.6B"
DEFAULT_TIMEOUT = 30  # seconds
DEFAULT_LANGUAGE = "auto"

# Configuration keys
CONF_MODEL = "model"
CONF_TIMEOUT = "timeout"
CONF_LANGUAGE = "language"

# Supported languages for Qwen3-ASR
SUPPORTED_LANGUAGES = [
    "auto",  # Auto-detect
    "zh-CN",  # Chinese (Simplified)
    "en-US",  # English
    "ja-JP",  # Japanese
    "ko-KR",  # Korean
]

# Language mapping: HA language code -> Qwen3-ASR language parameter
LANGUAGE_MAP = {
    "auto": None,  # Auto-detect
    "zh-CN": "Chinese",
    "zh": "Chinese",
    "en-US": "English",
    "en": "English",
    "ja-JP": "Japanese",
    "ja": "Japanese",
    "ko-KR": "Korean",
    "ko": "Korean",
}

# Model options (model size parameter sent to API)
AVAILABLE_MODELS = [
    "0.6B",  # mlx-community/Qwen3-ASR-0.6B-8bit
    "1.7B",  # mlx-community/Qwen3-ASR-1.7B-8bit
]

# Model display names
MODEL_NAMES = {
    "0.6B": "Qwen3-ASR 0.6B (Fast)",
    "1.7B": "Qwen3-ASR 1.7B (Accurate)",
}

# Timeout range
MIN_TIMEOUT = 10
MAX_TIMEOUT = 300

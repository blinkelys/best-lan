"""Runtime configuration for the bot, editable from the admin panel.

Values are stored as JSON in data/config.json (ignored by git). Discord IDs
are stored as strings, because JavaScript cannot represent 64-bit integers
exactly and the admin panel reads this data as JSON.
"""

import json
import os
import threading

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.environ.get(
    "BOT_CONFIG_PATH", os.path.join(BASE_DIR, "data", "config.json")
)

MAX_WELCOME_MESSAGE_LENGTH = 1000

# Keys whose values are Discord snowflake IDs (or None when unset).
ID_KEYS = (
    "welcome_channel_id",
    "jtc_trigger_channel_id",
    "jtc_category_id",
    "jtc_admin_role_id",
)

DEFAULTS = {
    "welcome_enabled": True,
    "welcome_channel_id": "1577237690108354581",
    "welcome_message": "Welcome {member}! Ready for the BEST LAN?!",
    "jtc_enabled": True,
    "jtc_trigger_channel_id": "1575416554013724672",
    "jtc_category_id": "1574333483277353022",
    "jtc_admin_role_id": "1574333666140753970",
}

_lock = threading.Lock()
_cache = None


def _read_file():
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        return {}
    except (OSError, json.JSONDecodeError) as error:
        print(f"Could not read {CONFIG_PATH}: {error}", flush=True)
        return {}

    return data if isinstance(data, dict) else {}


def _write_file(data):
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    tmp_path = f"{CONFIG_PATH}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
    # Atomic replace, so a crash never leaves a half-written file.
    os.replace(tmp_path, CONFIG_PATH)


def get_config():
    """Return a copy of the full config, with defaults for missing keys."""
    global _cache
    with _lock:
        if _cache is None:
            stored = _read_file()
            _cache = {
                key: stored.get(key, default) for key, default in DEFAULTS.items()
            }
        return dict(_cache)


def get_id(key):
    """Return a config ID as int, or None if unset."""
    value = get_config().get(key)
    return int(value) if value else None


def validate_update(update):
    """Validate a partial config update. Returns cleaned values or raises ValueError."""
    if not isinstance(update, dict):
        raise ValueError("Body must be a JSON object")

    unknown = set(update) - set(DEFAULTS)
    if unknown:
        raise ValueError(f"Unknown keys: {', '.join(sorted(unknown))}")

    cleaned = {}

    for key, value in update.items():
        if key in ID_KEYS:
            if value in (None, ""):
                cleaned[key] = None
            elif isinstance(value, str) and value.isdigit() and 15 <= len(value) <= 20:
                cleaned[key] = value
            else:
                raise ValueError(f"{key} must be a Discord ID")

        elif key in ("welcome_enabled", "jtc_enabled"):
            if not isinstance(value, bool):
                raise ValueError(f"{key} must be true or false")
            cleaned[key] = value

        elif key == "welcome_message":
            if not isinstance(value, str) or not value.strip():
                raise ValueError("welcome_message must be a non-empty string")
            if len(value) > MAX_WELCOME_MESSAGE_LENGTH:
                raise ValueError(
                    f"welcome_message must be at most {MAX_WELCOME_MESSAGE_LENGTH} characters"
                )
            cleaned[key] = value

    return cleaned


def update_config(update):
    """Validate and persist a partial update. Returns the new full config."""
    global _cache
    cleaned = validate_update(update)
    current = get_config()
    current.update(cleaned)

    with _lock:
        _write_file(current)
        _cache = current

    return dict(current)

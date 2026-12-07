"""Configuration management for AES Game Builder.

Loads API tokens and settings from ~/.config/aes-game/config.yaml
and environment variables (env vars take precedence).
"""

import os
from pathlib import Path
from typing import Any, cast

import yaml
from rich.console import Console

CONFIG_DIR = Path.home() / ".config" / "aes-game"
CONFIG_FILE = CONFIG_DIR / "config.yaml"

console = Console()

CONFIG_DIR = Path.home() / ".config" / "aes-game"
CONFIG_FILE = CONFIG_DIR / "config.yaml"


DEFAULT_CONFIG = {
    "google_fonts_api_key": "",
    "freesound_token": "",
    "opengameart_token": "",
    "sketchfab_token": "",
    "default_licenses": ["CC0", "CC-BY", "MIT", "OGA-BY", "OFL-1.1"],
    "asset_sources": ["itch", "google-fonts", "fontsquirrel"],
    "rate_limit_seconds": 2.0,
    "download_timeout_seconds": 120,
}


def _load_yaml_config() -> dict[str, Any]:
    """Load config from YAML file if it exists."""
    if CONFIG_FILE.exists():
        try:
            with CONFIG_FILE.open(encoding="utf-8") as f:
                data = yaml.safe_load(f)
                return data if isinstance(data, dict) else {}
        except Exception:
            pass
    return {}


def get_config(key: str, default: Any = None) -> Any:
    """Get configuration value.

    Priority: environment variable > config file > default config > provided default.

    Environment variable names are uppercase with AES_GAME_ prefix:
    e.g., GOOGLE_FONTS_API_KEY -> AES_GAME_GOOGLE_FONTS_API_KEY
    """
    # 1. Environment variable (AES_GAME_ prefix)
    env_key = f"AES_GAME_{key.upper()}"
    if env_key in os.environ:
        return os.environ[env_key]

    # 2. Legacy environment variable (no prefix)
    legacy_key = key.upper()
    if legacy_key in os.environ:
        return os.environ[legacy_key]

    # 3. Config file
    file_config = _load_yaml_config()
    if key in file_config:
        return file_config[key]

    # 4. Default config
    if key in DEFAULT_CONFIG:
        return DEFAULT_CONFIG[key]

    return default


def set_config(key: str, value: Any) -> None:
    """Set configuration value in the YAML file."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    config = _load_yaml_config()
    config[key] = value
    with CONFIG_FILE.open("w", encoding="utf-8") as f:
        yaml.safe_dump(config, f, sort_keys=False, allow_unicode=True)


def get_all_config() -> dict[str, Any]:
    """Get all configuration merged (env > file > defaults)."""
    result = DEFAULT_CONFIG.copy()
    file_config = _load_yaml_config()
    result.update(file_config)
    # Environment variables override
    for key in DEFAULT_CONFIG:
        env_key = f"AES_GAME_{key.upper()}"
        if env_key in os.environ:
            result[key] = os.environ[env_key]
        elif key.upper() in os.environ:
            result[key] = os.environ[key.upper()]
    return result


def show_config() -> None:
    """Print current configuration (masking sensitive values)."""
    config = get_all_config()
    console.print("AES Game Builder Configuration")
    console.print("=" * 40)
    for key, value in config.items():
        if "key" in key.lower() or "token" in key.lower() or "secret" in key.lower():
            display = "***" if value else "(not set)"
        else:
            display = value
        console.print(f"  {key}: {display}")
    console.print(f"\nConfig file: {CONFIG_FILE}")
    console.print(f"Config file exists: {CONFIG_FILE.exists()}")


# Convenience getters for specific tokens
def get_google_fonts_api_key() -> str:
    return cast(str, get_config("google_fonts_api_key", ""))


def get_freesound_token() -> str:
    return cast(str, get_config("freesound_token", ""))


def get_opengameart_token() -> str:
    return cast(str, get_config("opengameart_token", ""))


def get_sketchfab_token() -> str:
    return cast(str, get_config("sketchfab_token", ""))


def get_allowed_licenses() -> list[str]:
    return cast(list[str], get_config("default_licenses", ["CC0", "CC-BY", "MIT", "OGA-BY", "OFL-1.1"]))


def get_asset_sources() -> list[str]:
    return cast(list[str], get_config("asset_sources", ["itch", "google-fonts", "fontsquirrel"]))


def get_rate_limit() -> float:
    return cast(float, get_config("rate_limit_seconds", 2.0))


def get_download_timeout() -> int:
    return cast(int, get_config("download_timeout_seconds", 120))

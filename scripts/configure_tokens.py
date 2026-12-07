#!/usr/bin/env python3
"""Configure API tokens for AES Game Builder."""

import sys
import yaml
from pathlib import Path


def prompt(key: str, current: str = "") -> str:
    """Prompt user for input with optional current value."""
    if current:
        val = input(f"{key} [{current}]: ").strip()
        return val if val else current
    else:
        val = input(f"{key}: ").strip()
        return val


def main() -> int:
    config_dir = Path.home() / ".config" / "aes-game"
    config_dir.mkdir(parents=True, exist_ok=True)
    config_file = config_dir / "config.yaml"

    # Load existing config
    config = {}
    if config_file.exists():
        config = yaml.safe_load(config_file.open()) or {}

    print("Enter your API tokens (press Enter to skip):")
    print()

    google_key = prompt("Google Fonts API Key", config.get("google_fonts_api_key", ""))
    freesound_token = prompt("Freesound Token", config.get("freesound_token", ""))
    opengameart_token = prompt("OpenGameArt Token", config.get("opengameart_token", ""))
    sketchfab_token = prompt("Sketchfab Token", config.get("sketchfab_token", ""))

    config["google_fonts_api_key"] = google_key
    config["freesound_token"] = freesound_token
    config["opengameart_token"] = opengameart_token
    config["sketchfab_token"] = sketchfab_token

    config_file.parent.mkdir(parents=True, exist_ok=True)
    with config_file.open("w") as f:
        yaml.safe_dump(config, f, sort_keys=False, allow_unicode=True)

    print(f"\n✅ Configuration saved to {config_file}")
    print("You can now use all asset sources!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
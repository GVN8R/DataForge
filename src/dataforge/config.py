
import json
from pathlib import Path


DEFAULT_CONFIG = {
    "database_path": "dataforge.db",
    "report_directory": "reports",
    "log_file": "logs/dataforge.log"
}


def validate_config(config):
    if not isinstance(config, dict):
        raise TypeError("Configuration must be a dictionary.")

    unknown_keys = set(config) - set(DEFAULT_CONFIG)

    if unknown_keys:
        raise ValueError(
            f"Unknown configuration options: {sorted(unknown_keys)}"
        )

    for key, value in config.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(
                f"Configuration option '{key}' must be a non-empty string."
            )

    return True


def load_config(config_path=None):
    if config_path is None:
        return DEFAULT_CONFIG.copy()

    path = Path(config_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {config_path}"
        )

    try:
        with path.open("r", encoding="utf-8") as file:
            config = json.load(file)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid JSON configuration file: {config_path}"
        ) from error

    validate_config(config)

    merged_config = DEFAULT_CONFIG.copy()
    merged_config.update(config)

    return merged_config


def save_config(config, config_path):
    validate_config(config)

    path = Path(config_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    merged_config = DEFAULT_CONFIG.copy()
    merged_config.update(config)

    with path.open("w", encoding="utf-8") as file:
        json.dump(merged_config, file, indent=4)

    return path


import json
import pytest

from dataforge.config import (
    DEFAULT_CONFIG,
    load_config,
    save_config,
    validate_config
)


def test_load_config_returns_defaults():
    config = load_config()

    assert config == DEFAULT_CONFIG
    assert config is not DEFAULT_CONFIG


def test_load_config_reads_custom_values(tmp_path):
    config_path = tmp_path / "config.json"

    config_path.write_text(
        json.dumps({
            "database_path": "custom.db",
            "log_file": "custom.log"
        }),
        encoding="utf-8"
    )

    config = load_config(config_path)

    assert config["database_path"] == "custom.db"
    assert config["log_file"] == "custom.log"
    assert config["report_directory"] == "reports"


def test_load_config_rejects_invalid_json(tmp_path):
    config_path = tmp_path / "config.json"
    config_path.write_text("{invalid json", encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid JSON"):
        load_config(config_path)


def test_load_config_rejects_non_dictionary(tmp_path):
    config_path = tmp_path / "config.json"
    config_path.write_text('["invalid"]', encoding="utf-8")

    with pytest.raises(TypeError):
        load_config(config_path)


def test_validate_config_rejects_unknown_keys():
    with pytest.raises(ValueError, match="Unknown"):
        validate_config({"unknown_option": "value"})


def test_validate_config_rejects_empty_values():
    with pytest.raises(ValueError):
        validate_config({"database_path": "   "})


def test_validate_config_rejects_non_string_values():
    with pytest.raises(ValueError):
        validate_config({"database_path": 123})


def test_save_config_creates_file_and_can_reload(tmp_path):
    config_path = tmp_path / "settings" / "config.json"

    save_config(
        {"database_path": "test.db"},
        config_path
    )

    config = load_config(config_path)

    assert config["database_path"] == "test.db"
    assert config["report_directory"] == "reports"
    assert config_path.exists()

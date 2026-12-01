"""Tests for configuration file loading in docling-serve settings."""

import json
import tempfile
from pathlib import Path

import pytest
import yaml

from docling_serve.settings import DoclingServeSettings

EXAMPLES_DIR = Path(__file__).parent.parent / "examples"


def test_load_yaml_config(monkeypatch):
    """Test loading configuration from YAML file."""
    config_data = {
        "default_vlm_preset": "custom_preset",
        "allowed_vlm_presets": ["preset1", "preset2"],
        "allowed_target_types": ["zip", "presigned_url"],
    }

    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
        yaml.dump(config_data, f)
        config_path = f.name

    try:
        monkeypatch.setenv("DOCLING_SERVE_CONFIG_FILE", config_path)
        settings = DoclingServeSettings()

        assert settings.default_vlm_preset == "custom_preset"
        assert settings.allowed_vlm_presets == ["preset1", "preset2"]
        assert settings.allowed_target_types == ["zip", "presigned_url"]
    finally:
        Path(config_path).unlink()


def test_load_json_config(monkeypatch):
    """Test loading configuration from JSON file."""
    config_data = {"default_picture_description_preset": "json_preset"}

    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump(config_data, f)
        config_path = f.name

    try:
        monkeypatch.setenv("DOCLING_SERVE_CONFIG_FILE", config_path)
        settings = DoclingServeSettings()

        assert settings.default_picture_description_preset == "json_preset"
    finally:
        Path(config_path).unlink()


def test_env_overrides_config_file(monkeypatch):
    """Test that ENV variables override config file values."""
    config_data = {"default_vlm_preset": "config_value"}

    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
        yaml.dump(config_data, f)
        config_path = f.name

    try:
        monkeypatch.setenv("DOCLING_SERVE_CONFIG_FILE", config_path)
        monkeypatch.setenv("DOCLING_SERVE_DEFAULT_VLM_PRESET", "env_value")

        settings = DoclingServeSettings()
        assert settings.default_vlm_preset == "env_value"
    finally:
        Path(config_path).unlink()


def test_nonexistent_config_file_ignored(monkeypatch):
    """Test that nonexistent config file is silently ignored."""
    monkeypatch.setenv("DOCLING_SERVE_CONFIG_FILE", "/nonexistent/config.yaml")

    settings = DoclingServeSettings()
    assert settings.default_vlm_preset == "granite_docling_v2_500m"


def test_invalid_yaml_ignored(monkeypatch):
    """Test that invalid YAML is silently ignored."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
        f.write("invalid: yaml: [")
        config_path = f.name

    try:
        monkeypatch.setenv("DOCLING_SERVE_CONFIG_FILE", config_path)
        settings = DoclingServeSettings()
        assert settings.default_vlm_preset == "granite_docling_v2_500m"
    finally:
        Path(config_path).unlink()


@pytest.mark.parametrize("filename", ["config.yaml", "config.json"])
def test_example_config_files(monkeypatch, filename):
    """Test that the example config files referenced in the docs load cleanly."""
    config_path = EXAMPLES_DIR / filename
    with open(config_path) as f:
        if config_path.suffix == ".json":
            config_data = json.load(f)
        else:
            config_data = yaml.safe_load(f)

    monkeypatch.setenv("DOCLING_SERVE_CONFIG_FILE", str(config_path))
    settings = DoclingServeSettings()

    # Unknown keys are kept as extras instead of being rejected, so a typo or a
    # renamed setting in an example would otherwise be ignored silently.
    assert settings.model_extra == {}
    assert settings.model_dump(mode="json", include=set(config_data)) == config_data


def test_example_config_files_match():
    """Test that the YAML and JSON examples describe the same configuration."""
    with open(EXAMPLES_DIR / "config.yaml") as f:
        yaml_data = yaml.safe_load(f)
    with open(EXAMPLES_DIR / "config.json") as f:
        json_data = json.load(f)

    assert yaml_data == json_data

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def load_config() -> Dict[str, Any]:
    config_path = repo_root() / "config" / "posters.json"
    with config_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def resolve_template_path(config: Dict[str, Any]) -> Path:
    return (repo_root() / config["template_pdf"]).resolve()


def get_qr_max_chars(config: Dict[str, Any]) -> int:
    return int(config.get("qr_max_chars", 3000))


def get_qr_settings(poster: Dict[str, Any], device: str) -> Dict[str, Any]:
    qr_config = poster.get("qr", {})
    settings = dict(qr_config.get("default", {}))
    device_settings = qr_config.get(device.lower())
    if isinstance(device_settings, dict):
        settings.update(device_settings)
    return settings

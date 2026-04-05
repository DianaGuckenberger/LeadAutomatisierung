from __future__ import annotations

import configparser
from pathlib import Path

CONFIG_FILE = Path("config.ini")


def load_config() -> configparser.ConfigParser:
    config = configparser.ConfigParser()
    config.read(CONFIG_FILE)
    return config


def get_folder(path: Path, section: str, option: str, fallback: str) -> Path:
    config = load_config()
    return Path(config.get(section, option, fallback=fallback))


def get_access_driver() -> str:
    config = load_config()
    return config.get("access", "driver", fallback="Microsoft Access Driver (*.mdb, *.accdb)")

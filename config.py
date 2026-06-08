from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass
class AttributeConfig:
    name: str
    poll_period_ms: int = 1000
    history_length: int = 5000
    color: str = "y"
    visible: bool = True


@dataclass
class AppConfig:
    refresh_period_ms: int
    attributes: list[AttributeConfig]


def load_config(filename: str) -> AppConfig:
    with open(filename) as f:
        data = yaml.safe_load(f)
    attributes = [AttributeConfig(**entry) for entry in data["attributes"]]

    return AppConfig(
        refresh_period_ms=data.get(
            "refresh_period_ms",
            200,
        ),
        attributes=attributes,
    )
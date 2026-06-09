from dataclasses import dataclass
from pathlib import Path
import yaml
from models import AttributeConfig


# @dataclass
# class AttributeConfig:
#     name: str
#     poll_period_ms: int = 1000
#     history_length: int = 5000
#     color: str | None = None
#     visible: bool = True


@dataclass
class AppConfig:
    refresh_period_ms: int
    default_colors: list[str]
    attributes: list[AttributeConfig]


def load_config(filename: str) -> AppConfig:
    with open(filename) as f:
        data = yaml.safe_load(f)
    default_colors = data.get(
        "default_colors", ["#1F77B4", "#FF7F0E", "#2CA02C", "#D62728", "#9467BD",])
    color_index = 0
    
    attributes = []
    for entry in data["attributes"]:
        cfg = dict(entry)
        if cfg.get("color") is None:
            cfg["color"] = default_colors[color_index % len(default_colors)]
            color_index += 1
        attributes.append(AttributeConfig(**cfg))

    return AppConfig(
        refresh_period_ms=data.get(
            "refresh_period_ms",
            200,
        ),
        default_colors=default_colors,
        attributes=attributes,
    )
from dataclasses import dataclass
from pathlib import Path
import yaml
from models import AttributeConfig, AppConfig


def load_app_config(filename: str) -> AppConfig:
    with open(filename) as f:
        data = yaml.safe_load(f)
    return AppConfig(
        refresh_period_ms=data.get("refresh_period_ms", 200,),
        default_colors=data.get(
            "default_colors",
            [
                "#1F77B4",
                "#FF7F0E",
                "#2CA02C",
                "#D62728",
                "#9467BD",
            ],
        ),
        attributes=[],
        live_window_presets = data.get("live_window_presets", [5, 15, 30, 60],)
    )


def load_workspace(filename: str, default_colors: list[str],) -> list[AttributeConfig]:
    with open(filename) as f:
        data = yaml.safe_load(f)
    color_index = 0
    attributes = []
    for entry in data.get("attributes", []):
        cfg = dict(entry)
        if cfg.get("color") is None:
            cfg["color"] = default_colors[color_index % len(default_colors)]
            color_index += 1
        attributes.append(AttributeConfig(**cfg))
    return attributes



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
    live_window_presets = data.get("live_window_presets", [5, 15, 30, 60],)

    return AppConfig(
        refresh_period_ms=data.get("refresh_period_ms", 200,),
        default_colors=default_colors,
        attributes=attributes,
        live_window_presets=live_window_presets
    )
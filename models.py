from dataclasses import dataclass

@dataclass
class AttributeConfig:
    attribute: str
    alias: str | None = None
    unit: str | None = None
    color: str | None = None
    marker: str | None = None
    poll_period_ms: int = 1000
    history_length: int = 5000
    visible: bool = True
    show_line: bool = True

    @property
    def display_name(self) -> str:
        return self.alias or self.attribute
    
@dataclass
class AppConfig:
    refresh_period_ms: int
    default_colors: list[str]
    attributes: list[AttributeConfig]
    live_window_presets: list[int]
    workspace_filename: str | None = None
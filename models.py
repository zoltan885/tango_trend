from dataclasses import dataclass

@dataclass
class AttributeConfig:
    attribute: str
    alias: str | None = None
    poll_period_ms: int = 1000
    history_length: int = 5000
    color: str | None = None
    visible: bool = True

    @property
    def display_name(self) -> str:
        return self.alias or self.attribute
    
@dataclass
class AppConfig:
    refresh_period_ms: int
    default_colors: list[str]
    attributes: list[AttributeConfig]
    workspace_filename: str | None = None
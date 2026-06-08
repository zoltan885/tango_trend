from dataclasses import dataclass

@dataclass
class AttributeConfig:
    name: str
    poll_period_ms: int = 1000
    history_length: int = 5000
    pen: str = "yellow"
    visible: bool = True
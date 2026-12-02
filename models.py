from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

@dataclass(frozen=True)
class Rate:
    asset: str
    source: str
    value: float
    fetched_at: datetime

class RateSource(Protocol):
    name: str
    def fetch(self) -> list[Rate]: ...
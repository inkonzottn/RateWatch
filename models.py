from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from dataclasses import dataclass
from datetime import datetime


@dataclass
class Rate:
    asset: str
    quote: str
    source: str
    value: float
    fetched_at: datetime

class RateSource(Protocol):
    name: str
    def fetch(self) -> list[Rate]: ...
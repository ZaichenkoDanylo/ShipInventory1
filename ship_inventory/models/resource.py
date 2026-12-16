from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Resource:
    name: str
    quantity: Decimal

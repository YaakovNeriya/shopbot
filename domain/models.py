from dataclasses import dataclass, field
from enum import Enum, auto
from typing import List, Optional

class SelectionPolicy(Enum):
    CHEAPEST = auto()
    FIRST = auto()

@dataclass(slots=True)
class Product:
    # השדות הנדרשים לפי דרישות המטלה
    id: str               #[cite: 1]
    title: str            #[cite: 1]
    price: float          #[cite: 1]
    currency: str         #[cite: 1]
    product_url: str      #[cite: 1]
    source: str           #[cite: 1]
    # שדה נוסף עבור התמונה שנדרש להציג ב-UI
    image_url: Optional[str] = None  #[cite: 1]

@dataclass(slots=True)
class Cart:
    items: List[Product] = field(default_factory=list)
    
    @property
    def total_price(self) -> float:
        return sum(item.price for item in self.items)

@dataclass(slots=True)
class Order:
    order_id: str
    cart: Cart
    status: str = "PENDING"
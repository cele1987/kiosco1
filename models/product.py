from dataclasses import dataclass


@dataclass
class Product:
    id: int | None
    name: str
    category: str
    cost_price: float
    sale_price: float
    stock: int
    code: str | None = None

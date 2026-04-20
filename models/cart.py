from dataclasses import dataclass


@dataclass
class CartItem:
    product_id: int
    product_name: str
    quantity: int
    unit_price: float
    cost_price: float
    stock_available: int
    promo_total: float | None = None
    promo_note: str | None = None

    @property
    def original_total(self) -> float:
        return self.quantity * self.unit_price

    @property
    def line_total(self) -> float:
        return self.promo_total if self.promo_total is not None else self.original_total

    @property
    def discount_amount(self) -> float:
        return self.original_total - self.line_total

    @property
    def line_cost(self) -> float:
        return self.quantity * self.cost_price

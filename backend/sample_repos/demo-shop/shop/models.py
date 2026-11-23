from dataclasses import dataclass, field


@dataclass
class Product:
    sku: str
    name: str
    price_cents: int

    def __post_init__(self):
        if self.price_cents < 0:
            raise ValueError("price must be non-negative")


@dataclass
class LineItem:
    product: Product
    quantity: int = 1

    @property
    def total_cents(self) -> int:
        return self.product.price_cents * self.quantity


@dataclass
class Cart:
    items: list = field(default_factory=list)

from dataclasses import dataclass

from app.domain.value_objects.money import Money


@dataclass
class Order:
    order_id: str
    product_name: str
    amount: Money
    customer_email: str

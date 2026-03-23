from app.domain.entities.order import Order
from app.domain.repositories.order_repository import OrderRepository
from app.domain.value_objects.money import Money


class MockOrderRepository(OrderRepository):
    """Repositorio mock con pedidos de prueba precargados."""

    def __init__(self):
        self._orders: dict[str, Order] = {
            "ORD-1001": Order("ORD-1001", "Audífonos Bluetooth", Money(85.00), "cliente1@email.com"),
            "ORD-1002": Order("ORD-1002", "Monitor 27 pulgadas", Money(350.00), "cliente2@email.com"),
            "ORD-1003": Order("ORD-1003", "Teclado mecánico", Money(200.00), "cliente3@email.com"),
            "ORD-1004": Order("ORD-1004", "Laptop Gaming", Money(1200.00), "cliente4@email.com"),
            "ORD-1005": Order("ORD-1005", "Mouse inalámbrico", Money(25.50), "cliente5@email.com"),
        }

    def find_by_id(self, order_id: str) -> Order | None:
        return self._orders.get(order_id)

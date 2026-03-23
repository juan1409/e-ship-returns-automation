from app.domain.value_objects.money import Money

APPROVAL_THRESHOLD = 200.0


class RefundPolicy:
    """Política central de devoluciones de e-Ship."""

    @staticmethod
    def requires_approval(amount: Money) -> bool:
        return amount.exceeds(APPROVAL_THRESHOLD)

    @staticmethod
    def generate_return_code(order_id: str) -> str:
        return f"RET-{order_id[-4:]}-{hash(order_id) % 10000:04d}"

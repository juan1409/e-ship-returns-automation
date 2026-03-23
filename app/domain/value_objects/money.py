from dataclasses import dataclass


@dataclass(frozen=True)
class Money:
    amount: float
    currency: str = "USD"

    def __post_init__(self):
        if self.amount < 0:
            raise ValueError(f"El monto no puede ser negativo: {self.amount}")

    def exceeds(self, threshold: float) -> bool:
        return self.amount > threshold

    def __str__(self) -> str:
        return f"${self.amount:,.2f} {self.currency}"

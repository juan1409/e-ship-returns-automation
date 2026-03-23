from dataclasses import dataclass


@dataclass
class RefundInput:
    order_id: str
    customer_email: str
    reason: str
    image_path: str | None = None


@dataclass
class RefundOutput:
    request_id: str
    order_id: str
    amount: str
    status: str
    return_code: str | None
    message: str

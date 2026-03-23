from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid


class RefundStatus(Enum):
    PENDING = "pending"
    AUTO_APPROVED = "auto_approved"
    AWAITING_APPROVAL = "awaiting_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    ERROR = "error"


@dataclass
class RefundRequest:
    order_id: str
    customer_email: str
    reason: str
    image_path: str | None = None
    status: RefundStatus = RefundStatus.PENDING
    request_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    created_at: datetime = field(default_factory=datetime.now)
    return_code: str | None = None
    resolution_note: str | None = None

    def approve_auto(self, return_code: str) -> None:
        self.status = RefundStatus.AUTO_APPROVED
        self.return_code = return_code
        self.resolution_note = "Aprobación automática: monto <= $200 USD"

    def escalate(self) -> None:
        self.status = RefundStatus.AWAITING_APPROVAL
        self.resolution_note = "Escalado a supervisor: monto > $200 USD"

    def approve_by_supervisor(self, return_code: str) -> None:
        self.status = RefundStatus.APPROVED
        self.return_code = return_code
        self.resolution_note = "Aprobado por supervisor"

    def reject(self, reason: str) -> None:
        self.status = RefundStatus.REJECTED
        self.resolution_note = reason

    def mark_error(self, error: str) -> None:
        self.status = RefundStatus.ERROR
        self.resolution_note = error

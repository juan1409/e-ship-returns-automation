from abc import ABC, abstractmethod

from app.domain.entities.order import Order
from app.domain.entities.refund_request import RefundRequest


class ApprovalGateway(ABC):
    @abstractmethod
    def request_approval(self, request: RefundRequest, order: Order) -> bool:
        ...

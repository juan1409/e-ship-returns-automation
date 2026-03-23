import logging

from app.application.interfaces.approval_gateway import ApprovalGateway
from app.domain.entities.order import Order
from app.domain.entities.refund_request import RefundRequest

logger = logging.getLogger(__name__)


class MockApprovalGateway(ApprovalGateway):
    """Simula la aprobación de un supervisor (Slack/Teams).

    En producción, esto enviaría un mensaje interactivo a Slack/Teams
    y esperaría la respuesta del supervisor.
    """

    def __init__(self, auto_approve: bool = True):
        self.auto_approve = auto_approve

    def request_approval(self, request: RefundRequest, order: Order) -> bool:
        logger.info(
            "Solicitud de aprobación enviada al supervisor | "
            "request=%s | pedido=%s | monto=%s",
            request.request_id,
            order.order_id,
            order.amount,
        )

        approved = self.auto_approve

        status = "APROBADA" if approved else "RECHAZADA"
        logger.info("Respuesta del supervisor: %s", status)
        return approved

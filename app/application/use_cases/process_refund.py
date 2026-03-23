import logging
import time

from app.application.dto.refund_dto import RefundInput, RefundOutput
from app.application.interfaces.approval_gateway import ApprovalGateway
from app.application.interfaces.notification_gateway import NotificationGateway
from app.domain.entities.refund_request import RefundRequest
from app.domain.exceptions.domain_exceptions import (
    DuplicateRequestError,
    ExternalServiceError,
    InvalidImageError,
    InvalidInputError,
    OrderNotFoundError,
)
from app.domain.repositories.order_repository import OrderRepository
from app.domain.services.refund_policy import RefundPolicy

logger = logging.getLogger(__name__)

ALLOWED_IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")
MAX_RETRIES = 3
BACKOFF_BASE = 1  # segundos


class ProcessRefund:
    """Caso de uso principal: procesar una solicitud de devolución."""

    def __init__(
        self,
        order_repo: OrderRepository,
        notification: NotificationGateway,
        approval: ApprovalGateway,
    ):
        self.order_repo = order_repo
        self.notification = notification
        self.approval = approval
        self.policy = RefundPolicy()
        self._processed_orders: set[str] = set()

    def execute(self, input_data: RefundInput) -> RefundOutput:
        logger.info("Iniciando procesamiento | order_id=%s", input_data.order_id)

        # 1. Validar entrada
        self._validate(input_data)

        # 2. Verificar duplicados
        self._check_duplicate(input_data.order_id)

        # 3. Crear solicitud
        request = RefundRequest(
            order_id=input_data.order_id,
            customer_email=input_data.customer_email,
            reason=input_data.reason,
            image_path=input_data.image_path,
        )

        try:
            # 4. Buscar pedido
            order = self.order_repo.find_by_id(input_data.order_id)
            if order is None:
                raise OrderNotFoundError(input_data.order_id)

            logger.info("Pedido encontrado | monto=%s", order.amount)

            # 5. Aplicar política de devolución
            if self.policy.requires_approval(order.amount):
                logger.info("Monto > $200 USD → escalando a supervisor")
                request.escalate()
                approved = self._request_approval_with_retry(request, order)
                if approved:
                    return_code = self.policy.generate_return_code(order.order_id)
                    request.approve_by_supervisor(return_code)
                else:
                    request.reject("Supervisor rechazó la devolución")
            else:
                logger.info("Monto <= $200 USD → aprobación automática")
                return_code = self.policy.generate_return_code(order.order_id)
                request.approve_auto(return_code)

            # 6. Registrar como procesado
            self._processed_orders.add(input_data.order_id)

            # 7. Notificar resultado
            self._send_notification(request)

            logger.info(
                "Procesamiento completado | status=%s | code=%s",
                request.status.value,
                request.return_code,
            )

            return RefundOutput(
                request_id=request.request_id,
                order_id=request.order_id,
                amount=str(order.amount),
                status=request.status.value,
                return_code=request.return_code,
                message=request.resolution_note or "",
            )

        except OrderNotFoundError:
            request.mark_error(f"Pedido '{input_data.order_id}' no existe")
            logger.error("Pedido no encontrado: %s", input_data.order_id)
            self._send_notification(request)
            return RefundOutput(
                request_id=request.request_id,
                order_id=request.order_id,
                amount="N/A",
                status=request.status.value,
                return_code=None,
                message=request.resolution_note or "",
            )

        except ExternalServiceError as e:
            request.mark_error(str(e))
            logger.error("Error de servicio externo: %s", e)
            return RefundOutput(
                request_id=request.request_id,
                order_id=request.order_id,
                amount="N/A",
                status=request.status.value,
                return_code=None,
                message=str(e),
            )

    def _validate(self, input_data: RefundInput) -> None:
        if not input_data.order_id or not input_data.order_id.strip():
            raise InvalidInputError("El ID del pedido es obligatorio")
        if not input_data.customer_email or not input_data.customer_email.strip():
            raise InvalidInputError("El email del cliente es obligatorio")
        if input_data.image_path:
            self._validate_image(input_data.image_path)

    def _validate_image(self, image_path: str) -> None:
        lower = image_path.lower()
        if not any(lower.endswith(ext) for ext in ALLOWED_IMAGE_EXTENSIONS):
            raise InvalidImageError(
                f"Extensión no soportada: '{image_path}'. "
                f"Formatos permitidos: {', '.join(ALLOWED_IMAGE_EXTENSIONS)}"
            )

    def _check_duplicate(self, order_id: str) -> None:
        if order_id in self._processed_orders:
            logger.warning("Solicitud duplicada detectada | order_id=%s", order_id)
            raise DuplicateRequestError(order_id)

    def _request_approval_with_retry(self, request, order) -> bool:
        """Solicita aprobación al supervisor con reintentos y backoff exponencial."""
        last_error = None
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                logger.info("Intento de aprobación %d/%d", attempt, MAX_RETRIES)
                return self.approval.request_approval(request, order)
            except Exception as e:
                last_error = e
                wait = BACKOFF_BASE * (2 ** (attempt - 1))
                logger.warning(
                    "Fallo en intento %d/%d: %s — reintentando en %ds",
                    attempt, MAX_RETRIES, e, wait,
                )
                if attempt < MAX_RETRIES:
                    time.sleep(wait)

        logger.error(
            "Aprobación fallida tras %d intentos: %s", MAX_RETRIES, last_error
        )
        raise ExternalServiceError("approval", str(last_error))

    def _send_notification(self, request: RefundRequest) -> None:
        try:
            subject = f"Devolución {request.request_id} — {request.status.value}"
            body = (
                f"Pedido: {request.order_id}\n"
                f"Estado: {request.status.value}\n"
                f"Código de retorno: {request.return_code or 'N/A'}\n"
                f"Nota: {request.resolution_note or 'Sin nota'}"
            )
            self.notification.notify(request.customer_email, subject, body)
        except Exception as e:
            logger.warning("No se pudo enviar notificación: %s", e)

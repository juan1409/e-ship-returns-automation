import pytest

from app.application.dto.refund_dto import RefundInput
from app.application.use_cases.process_refund import ProcessRefund
from app.domain.exceptions.domain_exceptions import (
    DuplicateRequestError,
    InvalidImageError,
    InvalidInputError,
)
from app.infrastructure.gateways.mock_approval_gateway import MockApprovalGateway
from app.infrastructure.gateways.mock_notification_gateway import MockNotificationGateway
from app.infrastructure.repositories.mock_order_repository import MockOrderRepository

from app.application.interfaces.approval_gateway import ApprovalGateway
from app.domain.entities.order import Order
from app.domain.entities.refund_request import RefundRequest


# --- Gateway auxiliar para tests deterministas ---

class RejectingApprovalGateway(ApprovalGateway):
    """Siempre rechaza la aprobación (determinista para tests)."""
    def request_approval(self, request: RefundRequest, order: Order) -> bool:
        return False


class FailingApprovalGateway(ApprovalGateway):
    """Siempre falla al solicitar aprobación (simula servicio caído)."""
    def request_approval(self, request: RefundRequest, order: Order) -> bool:
        raise ConnectionError("Slack API no disponible")


# --- Fixtures ---

@pytest.fixture
def use_case():
    return ProcessRefund(
        order_repo=MockOrderRepository(),
        notification=MockNotificationGateway(),
        approval=MockApprovalGateway(auto_approve=True),
    )


# --- Tests de flujo principal ---

def test_auto_approval_under_200(use_case):
    result = use_case.execute(RefundInput(
        order_id="ORD-1001",  # $85
        customer_email="test@email.com",
        reason="Defectuoso",
    ))
    assert result.status == "auto_approved"
    assert result.return_code is not None


def test_auto_approval_at_200(use_case):
    result = use_case.execute(RefundInput(
        order_id="ORD-1003",  # $200
        customer_email="test@email.com",
        reason="Dañado",
    ))
    assert result.status == "auto_approved"


def test_supervisor_approval_over_200(use_case):
    result = use_case.execute(RefundInput(
        order_id="ORD-1002",  # $350
        customer_email="test@email.com",
        reason="Producto equivocado",
    ))
    assert result.status == "approved"
    assert result.return_code is not None


def test_supervisor_rejection():
    """Test determinista: el supervisor siempre rechaza."""
    uc = ProcessRefund(
        order_repo=MockOrderRepository(),
        notification=MockNotificationGateway(),
        approval=RejectingApprovalGateway(),
    )
    result = uc.execute(RefundInput(
        order_id="ORD-1004",  # $1200
        customer_email="test@email.com",
        reason="No lo quiero",
    ))
    assert result.status == "rejected"
    assert result.return_code is None
    assert "rechazó" in result.message


# --- Tests de errores ---

def test_order_not_found(use_case):
    result = use_case.execute(RefundInput(
        order_id="ORD-9999",
        customer_email="test@email.com",
        reason="Devolución",
    ))
    assert result.status == "error"
    assert "no existe" in result.message


def test_empty_order_id_raises(use_case):
    with pytest.raises(InvalidInputError):
        use_case.execute(RefundInput(
            order_id="",
            customer_email="test@email.com",
            reason="Sin ID",
        ))


def test_empty_email_raises(use_case):
    with pytest.raises(InvalidInputError):
        use_case.execute(RefundInput(
            order_id="ORD-1001",
            customer_email="",
            reason="Sin email",
        ))


# --- Tests de falla de servicio externo con reintentos ---

def test_external_service_failure_returns_error():
    """Cuando el servicio de aprobación falla tras reintentos, devuelve error controlado."""
    uc = ProcessRefund(
        order_repo=MockOrderRepository(),
        notification=MockNotificationGateway(),
        approval=FailingApprovalGateway(),
    )
    result = uc.execute(RefundInput(
        order_id="ORD-1002",  # $350 → requiere supervisor
        customer_email="test@email.com",
        reason="Servicio caído",
    ))
    assert result.status == "error"
    assert "Slack API" in result.message


# --- Tests de validación de imagen ---

def test_invalid_image_extension_raises(use_case):
    with pytest.raises(InvalidImageError):
        use_case.execute(RefundInput(
            order_id="ORD-1001",
            customer_email="test@email.com",
            reason="Imagen PDF",
            image_path="documento.pdf",
        ))


def test_valid_image_extension_passes(use_case):
    result = use_case.execute(RefundInput(
        order_id="ORD-1001",
        customer_email="test@email.com",
        reason="Con foto válida",
        image_path="evidencia.jpg",
    ))
    assert result.status == "auto_approved"


def test_valid_png_extension_passes(use_case):
    result = use_case.execute(RefundInput(
        order_id="ORD-1005",  # $25.50
        customer_email="test@email.com",
        reason="Con PNG",
        image_path="foto.png",
    ))
    assert result.status == "auto_approved"


# --- Tests de deduplicación ---

def test_duplicate_request_raises(use_case):
    """La segunda solicitud para el mismo pedido debe ser rechazada."""
    use_case.execute(RefundInput(
        order_id="ORD-1001",
        customer_email="test@email.com",
        reason="Primera solicitud",
    ))
    with pytest.raises(DuplicateRequestError):
        use_case.execute(RefundInput(
            order_id="ORD-1001",
            customer_email="test@email.com",
            reason="Solicitud duplicada",
        ))

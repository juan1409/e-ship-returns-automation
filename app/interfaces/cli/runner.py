import json
import logging
import sys

from app.application.dto.refund_dto import RefundInput
from app.application.use_cases.process_refund import ProcessRefund
from app.domain.exceptions.domain_exceptions import (
    DuplicateRequestError,
    InvalidImageError,
    InvalidInputError,
)
from app.infrastructure.config.settings import setup_logging
from app.infrastructure.gateways.mock_approval_gateway import MockApprovalGateway
from app.infrastructure.gateways.mock_notification_gateway import MockNotificationGateway
from app.infrastructure.repositories.mock_order_repository import MockOrderRepository

logger = logging.getLogger(__name__)


def build_use_case() -> ProcessRefund:
    return ProcessRefund(
        order_repo=MockOrderRepository(),
        notification=MockNotificationGateway(),
        approval=MockApprovalGateway(auto_approve=True),
    )


def run_from_json(path: str) -> None:
    with open(path, encoding="utf-8") as f:
        cases = json.load(f)

    if isinstance(cases, dict):
        cases = [cases]

    use_case = build_use_case()

    for i, case in enumerate(cases, 1):
        print(f"\n{'='*60}")
        print(f"  CASO {i}")
        print(f"{'='*60}")
        try:
            input_data = RefundInput(
                order_id=case.get("order_id", ""),
                customer_email=case.get("customer_email", ""),
                reason=case.get("reason", ""),
                image_path=case.get("image_path"),
            )
            result = use_case.execute(input_data)
            print(f"\n  Resultado:")
            print(f"    ID Solicitud : {result.request_id}")
            print(f"    Pedido       : {result.order_id}")
            print(f"    Monto        : {result.amount}")
            print(f"    Estado       : {result.status}")
            print(f"    Código       : {result.return_code or 'N/A'}")
            print(f"    Mensaje      : {result.message}")
        except (InvalidInputError, InvalidImageError) as e:
            print(f"\n  Error de validación: {e}")
        except DuplicateRequestError as e:
            print(f"\n  Solicitud duplicada: {e}")
        except Exception as e:
            print(f"\n  Error inesperado: {e}")


def run_demo() -> None:
    demo_cases = [
        {"order_id": "ORD-1001", "customer_email": "cliente1@email.com", "reason": "Producto defectuoso", "image_path": "foto_defecto.jpg"},
        {"order_id": "ORD-1002", "customer_email": "cliente2@email.com", "reason": "No corresponde a lo pedido"},
        {"order_id": "ORD-1003", "customer_email": "cliente3@email.com", "reason": "Llegó dañado", "image_path": "foto_daño.jpg"},
        {"order_id": "ORD-9999", "customer_email": "noexiste@email.com", "reason": "Quiero devolverlo"},
        {"order_id": "", "customer_email": "test@email.com", "reason": "Sin ID"},
        {"order_id": "ORD-1005", "customer_email": "cliente5@email.com", "reason": "Adjunto PDF", "image_path": "archivo.pdf"},
        {"order_id": "ORD-1001", "customer_email": "cliente1@email.com", "reason": "Reenvío del mismo pedido"},
    ]

    use_case = build_use_case()

    descriptions = [
        "Monto bajo ($85) -> aprobacion automatica",
        "Monto alto ($350) -> requiere supervisor",
        "Monto exacto ($200) -> limite, aprobacion automatica",
        "Pedido inexistente -> error controlado",
        "ID vacio -> validacion de entrada",
        "Imagen invalida (PDF) -> validacion de formato",
        "Solicitud duplicada (ORD-1001) -> deduplicacion",
    ]

    for i, (case, desc) in enumerate(zip(demo_cases, descriptions), 1):
        print(f"\n{'='*60}")
        print(f"  CASO {i}: {desc}")
        print(f"{'='*60}")
        try:
            input_data = RefundInput(**case)
            result = use_case.execute(input_data)
            print(f"\n  Resultado:")
            print(f"    ID Solicitud : {result.request_id}")
            print(f"    Pedido       : {result.order_id}")
            print(f"    Monto        : {result.amount}")
            print(f"    Estado       : {result.status}")
            print(f"    Código       : {result.return_code or 'N/A'}")
            print(f"    Mensaje      : {result.message}")
        except (InvalidInputError, InvalidImageError) as e:
            print(f"\n  Error de validación: {e}")
        except DuplicateRequestError as e:
            print(f"\n  Solicitud duplicada: {e}")
        except Exception as e:
            print(f"\n  Error inesperado: {e}")


def main():
    setup_logging()

    if len(sys.argv) > 1:
        json_path = sys.argv[1]
        logger.info("Ejecutando desde archivo: %s", json_path)
        run_from_json(json_path)
    else:
        logger.info("Ejecutando demo con casos de prueba integrados")
        run_demo()


if __name__ == "__main__":
    main()

import logging

from app.application.interfaces.mail_gateway import IncomingEmail, MailGateway

logger = logging.getLogger(__name__)


class MockMailGateway(MailGateway):
    """Simula la recepción de correos de devolución.

    En producción, esto se conectaría a un servicio de correo
    (Gmail API, Microsoft Graph, IMAP) para leer correos entrantes.
    """

    def __init__(self):
        self._emails: list[IncomingEmail] = [
            IncomingEmail(
                sender="cliente1@email.com",
                subject="Devolución pedido ORD-1001",
                body="Quiero devolver el pedido ORD-1001, el producto llegó defectuoso.",
                attachment_path="foto_defecto.jpg",
            ),
            IncomingEmail(
                sender="cliente2@email.com",
                subject="Devolución ORD-1002",
                body="El monitor no corresponde a lo que pedí. Pedido ORD-1002.",
            ),
        ]
        self._processed: set[int] = set()

    def fetch_unread(self) -> list[IncomingEmail]:
        unread = [
            email for i, email in enumerate(self._emails)
            if i not in self._processed
        ]
        logger.info("Correos sin leer encontrados: %d", len(unread))
        return unread

    def mark_as_processed(self, email_id: str) -> None:
        logger.info("Correo marcado como procesado: %s", email_id)

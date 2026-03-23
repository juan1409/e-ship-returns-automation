import logging

from app.application.interfaces.notification_gateway import NotificationGateway

logger = logging.getLogger(__name__)


class MockNotificationGateway(NotificationGateway):
    """Simula el envío de notificaciones por consola."""

    def notify(self, recipient: str, subject: str, body: str) -> bool:
        logger.info("─── NOTIFICACIÓN ENVIADA ───")
        logger.info("Para: %s", recipient)
        logger.info("Asunto: %s", subject)
        logger.info("Cuerpo:\n%s", body)
        logger.info("────────────────────────────")
        return True

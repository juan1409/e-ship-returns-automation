from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class IncomingEmail:
    sender: str
    subject: str
    body: str
    attachment_path: str | None = None


class MailGateway(ABC):
    """Contrato para recibir correos de solicitud de devolución."""

    @abstractmethod
    def fetch_unread(self) -> list[IncomingEmail]:
        ...

    @abstractmethod
    def mark_as_processed(self, email_id: str) -> None:
        ...

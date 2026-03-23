from abc import ABC, abstractmethod


class NotificationGateway(ABC):
    @abstractmethod
    def notify(self, recipient: str, subject: str, body: str) -> bool:
        ...

from abc import ABC, abstractmethod


class OCRGateway(ABC):
    """Contrato para extraer texto de imágenes adjuntas (evidencia del producto)."""

    @abstractmethod
    def extract_text(self, image_path: str) -> str:
        ...

import logging

from app.application.interfaces.ocr_gateway import OCRGateway

logger = logging.getLogger(__name__)


class MockOCRGateway(OCRGateway):
    """Simula la extracción de texto de imágenes.

    En producción, esto se conectaría a un servicio de OCR
    (Tesseract, AWS Textract, Google Vision) para procesar
    las fotos de evidencia del producto.
    """

    def extract_text(self, image_path: str) -> str:
        logger.info("Procesando imagen con OCR (mock): %s", image_path)
        return f"[Texto extraído de {image_path}]: Producto con daño visible en esquina inferior."

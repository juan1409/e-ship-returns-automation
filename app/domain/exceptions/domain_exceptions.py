class OrderNotFoundError(Exception):
    def __init__(self, order_id: str):
        super().__init__(f"Pedido no encontrado: {order_id}")
        self.order_id = order_id


class InvalidInputError(Exception):
    def __init__(self, detail: str):
        super().__init__(f"Entrada inválida: {detail}")
        self.detail = detail


class ExternalServiceError(Exception):
    def __init__(self, service: str, detail: str):
        super().__init__(f"Error en servicio externo [{service}]: {detail}")
        self.service = service
        self.detail = detail


class DuplicateRequestError(Exception):
    def __init__(self, order_id: str):
        super().__init__(f"Solicitud duplicada para pedido: {order_id}")
        self.order_id = order_id


class InvalidImageError(Exception):
    def __init__(self, detail: str):
        super().__init__(f"Imagen inválida: {detail}")
        self.detail = detail

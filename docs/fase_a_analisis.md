# Fase A — Levantamiento y Pensamiento Crítico

## 1. Preguntas clave al stakeholder

### P1: ¿Qué sucede si el cliente envía múltiples correos por el mismo pedido?
Se necesita saber si hay deduplicación o si cada correo genera una solicitud nueva. Sin esta regla, un mismo pedido podría procesarse varias veces generando códigos de retorno duplicados.

### P2: ¿Existe un tiempo límite para que el supervisor apruebe una devolución de alto valor?
Si el supervisor no responde en X horas, ¿se escala a otro supervisor, se aprueba automáticamente o se notifica al cliente del retraso? Esto define el SLA del flujo.

### P3: ¿La foto del producto es obligatoria para todos los casos o solo para ciertos tipos de devolución?
Si es obligatoria, el sistema debe rechazar solicitudes sin imagen. Si es opcional, cambia la validación de entrada.

### P4: ¿Existen reglas adicionales al umbral de $200 USD? (categorías de producto, antigüedad del pedido, historial del cliente)
El umbral de $200 podría no ser la única condición. Un cliente con historial de fraude o un pedido de hace 6 meses podrían tener tratamiento especial.

### P5: ¿En qué formato llegan los correos y qué variaciones existen en cómo los clientes escriben el ID del pedido?
Los clientes podrían escribir "ORD-1001", "ord 1001", "#1001" o simplemente "1001". Esto define si se necesita un parser inteligente o un formulario estructurado.

---

## 2. Análisis de riesgos

### Riesgo 1: Pedido inexistente o ID mal formado
**Escenario:** El cliente escribe un ID que no existe en la base de datos, sea por error de dedo o por un formato no reconocido.
**Mitigación:** Validar el formato del ID antes de consultar. Si no se encuentra, responder al cliente con un mensaje claro solicitando verificación, sin romper el flujo.

### Riesgo 2: Caída o timeout del servicio de aprobación (Slack/Teams)
**Escenario:** La API de Slack o Teams no responde cuando se necesita la aprobación del supervisor. El caso queda en limbo.
**Mitigación:** Implementar reintentos con backoff exponencial (máximo 3 intentos). Si falla, registrar el caso en una cola de pendientes y alertar al equipo de soporte. Establecer un TTL de aprobación.

### Riesgo 3: Imagen inválida o correo con formato inesperado
**Escenario:** El cliente adjunta un archivo corrupto, un PDF en vez de imagen, o el correo no tiene la estructura esperada.
**Mitigación:** Validar tipo MIME y tamaño del archivo antes de procesar. Si la imagen no se puede leer, aceptar la solicitud pero marcarla para revisión manual en vez de rechazarla automáticamente.

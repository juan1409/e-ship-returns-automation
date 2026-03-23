# e-Ship Returns Automation

Prueba de Concepto para automatizar el proceso de devoluciones de **e-Ship**, reemplazando el flujo manual (correo → agente → supervisor) por un sistema estructurado, resiliente y extensible.

---

## Herramienta elegida

**Python 3.11+** con arquitectura modular.

**¿Por qué Python y no n8n/Make/Zapier?**
- Permite demostrar separación de capas, principios SOLID y patrones de diseño a nivel código.
- Las integraciones externas están abstraídas tras interfaces, lo que facilita reemplazar mocks por implementaciones reales sin modificar la lógica de negocio.
- Facilita testing unitario del dominio y los casos de uso.

---

## Arquitectura

**Clean Architecture simplificada** con 4 capas:

| Capa | Responsabilidad | Ejemplo |
|------|----------------|---------|
| **Dominio** | Reglas de negocio puras | `RefundPolicy`, `Money`, `RefundRequest` |
| **Aplicación** | Orquestación del flujo | `ProcessRefund` (caso de uso) |
| **Infraestructura** | Detalles externos | Mocks de BD, notificaciones, aprobación |
| **Interface** | Punto de entrada | CLI runner, lectura de JSON |

La dependencia fluye hacia adentro: Infraestructura → Aplicación → Dominio. El dominio no conoce ni depende de nada externo.

---

## Estructura del proyecto

```
e-ship-returns-automation/
├── app/
│   ├── domain/                 # Reglas de negocio
│   │   ├── entities/           # RefundRequest, Order
│   │   ├── value_objects/      # Money
│   │   ├── services/           # RefundPolicy
│   │   ├── repositories/       # Contrato OrderRepository (ABC)
│   │   └── exceptions/         # Excepciones de dominio
│   ├── application/            # Casos de uso
│   │   ├── use_cases/          # ProcessRefund
│   │   ├── dto/                # RefundInput, RefundOutput
│   │   └── interfaces/         # Contratos de gateways (ABC)
│   ├── infrastructure/         # Implementaciones concretas
│   │   ├── repositories/       # MockOrderRepository
│   │   ├── gateways/           # MockNotification, MockApproval
│   │   └── config/             # Logging
│   └── interfaces/             # Puntos de entrada
│       └── cli/                # Runner CLI
├── tests/                      # Tests por capa
├── docs/                       # Fases A, B y D
├── data/                       # JSON de prueba
├── main.py                     # Punto de entrada
├── requirements.txt
└── README.md
```

---

## Cómo ejecutar

### Requisitos
- Python 3.11 o superior

### Instalación
```bash
pip install -r requirements.txt
```

### Ejecutar demo (casos integrados)
```bash
python main.py
```

Ejecuta 5 escenarios:
1. Monto bajo ($85) → aprobación automática
2. Monto alto ($350) → aprobación por supervisor
3. Monto exacto ($200) → límite, aprobación automática
4. Pedido inexistente → error controlado
5. ID vacío → validación de entrada

### Ejecutar desde archivo JSON
```bash
python main.py data/sample.json
```

### Ejecutar tests
```bash
pytest -v
```

---

## Patrones de diseño aplicados

| Patrón | Uso |
|--------|-----|
| **Repository** | Abstrae el acceso a datos de pedidos (`OrderRepository` → `MockOrderRepository`) |
| **Adapter** | Los gateways de notificación y aprobación son adaptadores intercambiables |
| **Strategy** | La `RefundPolicy` encapsula la regla de decisión del umbral, reemplazable sin tocar el caso de uso |
| **Dependency Injection** | `ProcessRefund` recibe sus dependencias por constructor |

---

## Principios aplicados

- **S** — Single Responsibility: cada clase tiene una sola razón de cambio.
- **O** — Open/Closed: se pueden agregar nuevas políticas o gateways sin modificar `ProcessRefund`.
- **L** — Liskov: cualquier implementación de `OrderRepository` o `NotificationGateway` es intercambiable.
- **I** — Interface Segregation: interfaces pequeñas y específicas por gateway.
- **D** — Dependency Inversion: el caso de uso depende de abstracciones, no de mocks concretos.
- **KISS** — Solución directa sin sobreingeniería.

---

## Manejo de errores

| Escenario | Comportamiento |
|-----------|---------------|
| ID vacío o email faltante | `InvalidInputError` antes de procesar |
| Pedido no encontrado | `OrderNotFoundError` → respuesta controlada con estado `error` |
| Servicio externo caído | `ExternalServiceError` → registro + respuesta degradada |
| Fallo en notificación | Warning en log, no interrumpe el flujo principal |

---

## Documentación de fases

- [`docs/fase_a_analisis.md`](docs/fase_a_analisis.md) — Preguntas de negocio y análisis de riesgos
- [`docs/fase_b_arquitectura.md`](docs/fase_b_arquitectura.md) — Diagrama de flujo y diseño de capas
- [`docs/fase_d_ia_vanguardia.md`](docs/fase_d_ia_vanguardia.md) — Propuesta de IA para análisis de sentimiento y control de costos

---

## Limitaciones y mejoras futuras

**Limitaciones actuales (PoC):**
- Datos de pedidos en memoria (mock), no hay persistencia real.
- Aprobación del supervisor simulada, sin integración real con Slack/Teams.
- No hay procesamiento real de imágenes ni OCR.

**Evolución hacia producción:**
- Reemplazar mocks por adaptadores reales (PostgreSQL, Slack API, servicio OCR).
- Agregar procesamiento asíncrono con colas (RabbitMQ, SQS).
- Implementar API REST con FastAPI como punto de entrada alternativo.
- Agregar análisis de sentimiento con IA (ver Fase D).
- Dashboard de seguimiento y métricas de operación.

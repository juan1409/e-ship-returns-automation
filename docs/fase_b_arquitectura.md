# Fase B — Diseño de Arquitectura

## Diagrama de flujo (Mermaid.js)

```mermaid
flowchart TD
    A[Cliente envía correo con ID pedido + foto] --> B[Trigger: nuevo correo recibido]
    B --> C{¿Datos completos? ID + email}
    C -- No --> D[Responder: datos incompletos]
    D --> END1[Fin — solicitud rechazada]

    C -- Sí --> E[Consultar pedido en BD]
    E --> F{¿Pedido existe?}
    F -- No --> G[Notificar: pedido no encontrado]
    G --> END2[Fin — error controlado]

    F -- Sí --> H[Obtener monto del pedido]
    H --> I{¿Monto > $200 USD?}

    I -- No --> J[Generar código de retorno]
    J --> K[Notificar cliente: devolución aprobada + código]
    K --> END3[Fin — aprobación automática]

    I -- Sí --> L[Enviar solicitud de aprobación al supervisor vía Slack/Teams]
    L --> M{¿Supervisor responde?}

    M -- Timeout/Error --> N[Reintentar hasta 3 veces]
    N --> O{¿Reintento exitoso?}
    O -- No --> P[Registrar en cola de pendientes + alertar soporte]
    P --> END4[Fin — pendiente manual]
    O -- Sí --> M

    M -- Aprobado --> Q[Generar código de retorno]
    Q --> R[Notificar cliente: aprobado por supervisor + código]
    R --> END5[Fin — aprobado por supervisor]

    M -- Rechazado --> S[Notificar cliente: devolución rechazada]
    S --> END6[Fin — rechazado]
```

## Capas de la arquitectura

```
┌─────────────────────────────────────────────┐
│              INTERFACE / ENTRADA             │
│         (CLI runner, Webhook, JSON)          │
├─────────────────────────────────────────────┤
│              APLICACIÓN                      │
│     (Caso de uso: ProcessRefund)            │
│     (DTOs, Interfaces de gateways)          │
├─────────────────────────────────────────────┤
│              DOMINIO                         │
│  (RefundRequest, Order, Money, RefundPolicy)│
│  (Excepciones, Contratos de repositorio)    │
├─────────────────────────────────────────────┤
│              INFRAESTRUCTURA                 │
│   (MockOrderRepository, MockNotification,   │
│    MockApproval, Config, Logging)           │
└─────────────────────────────────────────────┘
```

La lógica de negocio (dominio) no depende de ninguna capa externa. Las integraciones se inyectan mediante abstracciones (Dependency Inversion), lo que permite reemplazar mocks por implementaciones reales sin tocar el caso de uso.

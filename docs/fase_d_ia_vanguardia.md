# Fase D — Plus de Vanguardia: Análisis de Sentimiento con IA

## Pregunta 1: ¿Qué herramienta o API investigar?

**Recomendación principal:** API de Claude (Anthropic) o GPT (OpenAI) con un prompt de clasificación de sentimiento.

**Justificación:**
- Los LLMs generales ya tienen capacidad nativa de análisis de sentimiento sin necesidad de entrenar un modelo propio.
- Un prompt como: *"Clasifica el siguiente correo en una escala de urgencia: baja, media, alta, crítica. Responde solo con la categoría."* es suficiente para obtener una priorización.
- Para producción a escala, una alternativa más económica sería **AWS Comprehend** o **Google Cloud Natural Language**, que ofrecen análisis de sentimiento a menor costo por llamada.

**Alternativa híbrida:**
Usar un clasificador local ligero (como un modelo de HuggingFace con `distilbert-base-uncased-finetuned-sst-2-english`) para el 90% de los casos, y escalar al LLM solo para los casos ambiguos.

---

## Pregunta 2: ¿Cómo evitar que el costo se dispare con 100,000 correos?

### Estrategia de control de costos en 4 capas:

**Capa 1 — Prefiltro por reglas simples (costo: $0)**
Antes de llamar a cualquier API de IA, aplicar detección básica por palabras clave ("estafa", "demanda", "inaceptable", uso excesivo de mayúsculas o signos de exclamación). Si el prefiltro detecta enojo evidente, clasificar directamente como prioritario sin gastar en IA.

**Capa 2 — Modelo local liviano (costo: solo infraestructura)**
Para los correos que no caigan en el prefiltro, usar un modelo de sentimiento open-source (DistilBERT, ~67M parámetros) desplegado en una instancia pequeña. Clasifica el 80-90% de los casos restantes.

**Capa 3 — LLM solo para casos ambiguos (costo: mínimo)**
Si el modelo local tiene baja confianza (score entre 0.4 y 0.6), entonces enviar ese correo específico al LLM. Esto reduce las llamadas a la API de pago al 5-10% del volumen total.

**Capa 4 — Controles operativos**
- **Rate limiting:** máximo N llamadas al LLM por minuto.
- **Budget cap:** alerta cuando el gasto mensual supere un umbral.
- **Batch processing:** agrupar correos y procesarlos en lotes en horarios de menor demanda.
- **Caché:** si dos correos son idénticos o casi idénticos, reutilizar la clasificación anterior.

### Estimación de costos con esta estrategia:
| Capa | % del volumen | Costo por correo |
|------|---------------|------------------|
| Prefiltro reglas | ~30% | $0 |
| Modelo local | ~60% | ~$0.0001 |
| LLM (API) | ~10% | ~$0.002 |

**Costo estimado para 100,000 correos: ~$26 USD/mes** en lugar de ~$200+ USD si se enviara todo al LLM.

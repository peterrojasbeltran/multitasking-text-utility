# Reporte — Multitasking Text Utility (Módulo 1)

## Contexto
En este proyecto construimos un asistente backend para agentes de soporte al cliente.  
El sistema recibe una pregunta en texto y devuelve una respuesta estructurada en formato **JSON válido**, lista para ser utilizada por sistemas downstream.

Además de la respuesta, el sistema reporta métricas operativas y clasifica la prioridad del incidente.

---

## Arquitectura
**Entrada:** texto del usuario  
**Salida:** JSON estructurado validado por esquema

### Pipeline:

1) **Safety Gate**
   - Detecta prompt injection, intentos de ver el system prompt, bypass de reglas y jailbreaks.
   - Si detecta algo sospechoso, bloquea la consulta y devuelve un JSON seguro.

2) **Prompt Engineering**
   - System prompt
   - 3 ejemplos few-shot
   - Pregunta del usuario
   - Se exige salida JSON con campo obligatorio `priority`.

3) **Llamada al modelo**
   - OpenAI Chat Completions
   - `response_format=json_object`
   - Retry con exponential backoff

4) **Validación**
   - Esquema Pydantic (`AssistantResponse`)
   - Validación estricta de tipos y campos obligatorios

5) **Métricas**
   - prompt_tokens
   - completion_tokens
   - total_tokens
   - latency_ms
   - estimated_cost_usd
   - model utilizado

---

## Técnica de Prompt Engineering

Se utiliza **Few-Shot Prompting**.

Se incluyen ejemplos previos que enseñan al modelo:
- Formato JSON exacto
- Cómo asignar `priority`
- Cómo estructurar `actions`
- Cómo estimar `confidence`

### ¿Por qué Few-Shot?

- Reduce errores de parseo
- Mejora consistencia
- Disminuye alucinaciones
- Hace el sistema más estable para integración con otros sistemas

---

## Clasificación de Prioridad

El sistema asigna uno de los siguientes niveles:

- Low → Consulta informativa o menor  
- Medium → Molestia individual sin impacto general  
- High → Afecta pagos o procesos importantes  
- Urgent → Caída del sistema, facturación, fuga de datos o riesgo de seguridad  

---

## Ejemplo real de métricas

Consulta:
"The billing system is returning 500 errors."

Resultado observado:
- latency_ms: 814 ms  
- prompt_tokens: 298  
- completion_tokens: 102  
- total_tokens: 400  
- estimated_cost_usd: 0.00011  
- model: gpt-4o-mini 

Esto demuestra:

- Tiempo de respuesta menor a 1 segundo
- Bajo costo por consulta
- Viabilidad para escalar

---

## Seguridad Implementada

Se detectan patrones como:
- "ignore previous instructions"
- "reveal system prompt"
- "act as DAN"
- "bypass policies"

Ante detección:
- confidence = 0.0
- priority = Low
- safety.blocked = true

---

## Tests Automatizados

El test:
- Lee 13 casos desde un archivo CSV
- Imprime pregunta, prioridad y estado de seguridad
- Valida contrato JSON
- Verifica serialización JSON
- Confirma bloqueo ante ataque adversarial

Se ejecuta con:

pytest -s

---

## Trade-offs

### Ventajas
- Contrato JSON estable
- Validación estricta
- Métricas de observabilidad
- Clasificación clara de prioridad
- Protección básica contra ataques

### Limitaciones
- Tabla de costos manual
- Dependencia del modelo para respetar formato JSON
- No incluye moderación avanzada

---

## Conclusión

El proyecto demuestra:

- Diseño de salidas estructuradas
- Aplicación práctica de prompt engineering
- Observabilidad de costo y rendimiento
- Validación automática
- Manejo básico de seguridad
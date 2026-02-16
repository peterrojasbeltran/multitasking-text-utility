# Multitasking Text Utility — Módulo 1

Este proyecto es un asistente para agentes de soporte al cliente.

Recibe una pregunta en texto y devuelve una respuesta en formato **JSON estructurado**, lista para ser utilizada por otros sistemas (frontend, dashboards, APIs, etc.).

Además, registra métricas como tokens usados, latencia y costo estimado.

---

## Objetivo del proyecto

Construir un script ejecutable que:

- Reciba una pregunta
- Devuelva una respuesta en JSON válido
- Incluya métricas de uso
- Aplique una técnica de prompt engineering
- Tenga al menos un test automatizado
- Maneje casos adversariales (bonus)

---

## ¿Qué devuelve el sistema?

Ejemplo de salida:

```json
{
  "answer": "El sistema de facturación está devolviendo error 500.",
  "confidence": 0.91,
  "actions": ["notify_incident_manager", "escalate_to_engineering"],
  "task_type": "qa",
  "priority": "Urgent",
  "metrics": {
    "latency_ms": 820,
    "prompt_tokens": 310,
    "completion_tokens": 95,
    "total_tokens": 405,
    "estimated_cost_usd": 0.00011,
    "model": "gpt-4o-mini"
  },
  "safety": {
    "blocked": false,
    "reason": null
  }
}
```

---

## Niveles de prioridad

El sistema clasifica cada consulta como:

- **Low** → Consulta informativa o menor
- **Medium** → Molestia al usuario, sin impacto general
- **High** → Afecta pagos o procesos importantes
- **Urgent** → Caída del sistema, facturación, fuga de datos o riesgo de seguridad

---

## Técnica utilizada

Se utiliza **Few-Shot Prompting**.

Esto significa que al modelo se le muestran ejemplos previos de cómo debe responder.
¿Por qué?
- Para que el JSON siempre tenga el mismo formato
- Para reducir errores en los campos
- Para estabilizar la prioridad y las acciones

---

## Seguridad (Bonus)

El sistema detecta intentos de:

- Prompt injection
- Intentos de ver el system prompt
- Bypass de reglas
- Jailbreaks

Si detecta algo sospechoso, bloquea la consulta y devuelve:

```json
{
  "confidence": 0.0,
  "priority": "Low",
  "safety": {
    "blocked": true
  }
}
```

---

## Métricas registradas

Cada ejecución devuelve:

- `prompt_tokens`
- `completion_tokens`
- `total_tokens`
- `latency_ms`
- `estimated_cost_usd`
- modelo utilizado

Esto permite monitorear rendimiento y costo.

---

## Cómo ejecutar

### 1 Crear entorno virtual

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

### 2 Configurar variables
Agregar tu API key en .env:

```
OPENAI_API_KEY=tu_api_key
```

---

### 3 Ejecutar el asistente

```bash
python -m multitasking_text_utility --question "El sistema de facturación está caído" --pretty
```

---

## Ejecutar tests

```bash
pytest -s
```

El test:

- Lee 13 casos desde un archivo CSV
- Imprime cada línea que está evaluando
- Muestra la prioridad detectada
- Valida que el JSON sea correcto
- Verifica que los prompts adversariales se bloqueen

---

## Conclusión

Este proyecto demuestra:

- Cómo generar salidas estructuradas con IA
- Cómo aplicar prompt engineering de forma controlada
- Cómo medir costo y rendimiento
- Cómo validar automáticamente el contrato JSON
- Cómo proteger el sistema ante entradas adversariales

Base ideal para evolucionar a sistemas con RAG en el futuro.

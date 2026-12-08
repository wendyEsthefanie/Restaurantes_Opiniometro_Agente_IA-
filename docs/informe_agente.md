# Informe Técnico Breve — Agente Inteligente (Restaurantes Opiniómetro)

* **Estudiante:** Wendy Esthefanie Mamani Villca
* **Materia:** Tópicos Especiales — Parcial Final (Entrega: 8 de diciembre de 2026)
* **Proyecto base:** *Restaurantes Opiniómetro* (Primer Parcial — FastAPI + React + PLN/ML)

---

## 1. Propósito, Caso de Uso e Integración
El agente extiende la aplicación web *Restaurantes Opiniómetro* mediante un asistente autónomo accesible desde la pestaña **Agente IA** (`frontend/src/components/AsistenteAgente.jsx`) y expuesto en el backend a través del endpoint `POST /api/v1/agent/run`.

* **Entrada:** Mensaje en lenguaje natural del personal o gerente del restaurante (texto de una reseña de cliente para analizar o consulta sobre políticas internas de atención y compensación).
* **Procesamiento:** Un único modelo de lenguaje (`gemini-3.5-flash-lite`) protegido por un *Harness* con reintentos controlados (`api/agent/brain.py`) clasifica la intención, invoca el servicio real de predicción de sentimientos del primer parcial (`herramienta_clasificar_resena`) y recupera el manual normativo del local (`herramienta_consultar_politicas`).
* **Resultado verificable:** Respuesta empática fundamentada en las políticas del restaurante, recomendación accionable para gerencia (en reseñas negativas) y registro auditable paso a paso en `api/data_agente/logs/ejecuciones_agente.jsonl`.

---

## 2. Diagrama de Flujo de la Arquitectura Agéntica

```text
                       [ Solicitud del Usuario ]
                                   │
                                   ▼
         ┌───────────────────────────────────────────────────┐
         │   PATRÓN 7: Router y Especialistas (router.py)    │
         │        Clasifica intención con Gemini LLM         │
         └───────────────────────────────────────────────────┘
            │                │                │             │
   ANALIZAR_RESENA   CONSULTA_POLITICAS  DATOS_INCOMPLETOS  FUERA_DE_ALCANCE
            │                │                │             │
            ▼                │                ▼             ▼
┌───────────────────────┐    │        [ Pide el texto ]  [ Rechaza por ]
│ PATRÓN 1: Tool Use    │    │        [ de la reseña  ]  [ guardrail   ]
│ (tools.py)            │    │
│ Clasificador ML 1er   │    │
│ Parcial -> POS/NEG    │    │
└───────────────────────┘    │
            │                │
            ▼                ▼
┌───────────────────────────────────────────────────────────┐
│        PATRÓN 4: Prompt Chaining (orchestrator.py)        │
│  1. Recupera manual de políticas (herramienta_politicas)  │
│  2. Combina Skill en Markdown + Resultado ML + Políticas  │
│  3. Segunda llamada a Gemini -> Redacta respuesta final   │
└───────────────────────────────────────────────────────────┘
                                   │
                                   ▼
            [ Respuesta + Traza registrada en JSONL ]
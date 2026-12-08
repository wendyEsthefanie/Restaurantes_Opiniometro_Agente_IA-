# Informe Técnico Breve — Agente Inteligente (Restaurantes Opiniómetro)

* **Estudiante:** Wendy Esthefanie Mamani Villca
* **Materia:** Tópicos avanzados de programacion  — Parcial Final (8 de diciembre de 2026)
* **Proyecto base:** *Restaurantes Opiniómetro* (Primer Parcial — FastAPI + React + PLN/ML supervisado sobre dataset Rest-Mex 2025)

---

## 1. Propósito, Caso de Uso e Integración con el Proyecto Base

* **Propósito y alcance:** Extiende la aplicación web *Restaurantes Opiniómetro* con un agente de inteligencia artificial (`gemini-3.5-flash-lite` protegido por un *Harness* en `api/agent/`) que automatiza la gestión de atención al cliente y el análisis operativo de reseñas gastronómicas.
* **Versión y servicio original reutilizado:** Conecta directamente con el modelo ganador del primer parcial (**Regresión Logística con stemming, unigramas + bigramas y $C = 10$**, F1 macro `0,9282`, accuracy `0,9846` y precisión en clase negativa `0,9187` sobre 16.143 reseñas de prueba) a través de `ServicioPrediccion`. Mientras el modelo clásico clasifica polaridad estadísticamente, el agente aporta comprensión contextual para reseñas mixtas y aplica el manual normativo del restaurante.
* **Caso de uso e integración web:** Accesible desde la pestaña **Agente IA** (`frontend/src/components/AsistenteAgente.jsx`) mediante el endpoint `POST /api/v1/agent/run`:
  * *Entrada:* Solicitud en lenguaje natural (texto de una reseña de cliente o consulta sobre políticas internas).
  * *Decisión y límites:* Valida la entrada, acota las herramientas permitidas y registra cada ejecución (ruta, herramientas, resultados y errores) en `api/data_agente/logs/ejecuciones_agente.jsonl`.
  * *Resultado verificable:* Respuesta empática fundamentada en las políticas del restaurante, acción interna recomendada para gerencia (en reseñas negativas) y traza auditable.

---

## 2. Diagrama de Flujo de la Arquitectura Agéntica

```text
                       [ Solicitud del Usuario ]
                                   │
                                   ▼
         ┌───────────────────────────────────────────────────┐
         │   PATRÓN 7: Router y Especialistas (router.py)    │
         │        Identifica intención con Gemini LLM        │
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
│  1. Recuperación documental (herramienta_politicas)       │
│  2. Combina Skill Markdown + Resultado ML + Políticas     │
│  3. Segunda llamada a Gemini -> Redacta respuesta final   │
└───────────────────────────────────────────────────────────┘
                                   │
                                   ▼
            [ Respuesta + Registro en ejecuciones_agente.jsonl ]
```

---

## 3. Justificación de los Patrones de Diseño Agéntico

Se implementaron **tres patrones** trabajando de forma coordinada dentro del mismo flujo:

1. **Patrón 7 — Router y especialistas (`api/agent/router.py`):**
   * *Justificación:* El agente recibe solicitudes de distinta naturaleza (análisis de opiniones, dudas sobre compensaciones, mensajes incompletos o consultas ajenas al negocio). Enrutar al inicio deriva cada solicitud al flujo especializado correspondiente, evita invocaciones innecesarias al modelo ML y aplica límites de dominio.
   * *Dónde interviene:* En la función `decidir_ruta()`, donde el LLM clasifica la intención en 4 rutas estrictas (`ANALIZAR_RESENA`, `CONSULTA_POLITICAS`, `DATOS_INCOMPLETOS`, `FUERA_DE_ALCANCE`).

2. **Patrón 1 — Tool use (`api/agent/tools.py`):**
   * *Justificación:* Evita que el LLM alucine clasificaciones de sentimiento o políticas de compensación, obligándolo a invocar herramientas deterministas con argumentos definidos.
   * *Dónde interviene:* En `herramienta_clasificar_resena()` (que ejecuta el clasificador real de Regresión Logística del primer parcial) y `herramienta_consultar_politicas()` (que recupera las reglas vigentes del manual del restaurante).

3. **Patrón 4 — Prompt chaining (`api/agent/orchestrator.py`):**
   * *Justificación:* Generar una respuesta útil requiere encadenar información secuencialmente: primero clasificar la reseña o intención, luego recuperar el manual normativo y finalmente redactar la respuesta al cliente y al gerente.
   * *Dónde interviene:* En `AgenteRestauranteOrchestrator.ejecutar()`, donde la salida estructurada del modelo ML se combina con las políticas recuperadas y las *Skills* en Markdown (`api/agent/skills/gestion_resenas.md` y `consulta_politicas.md`) para alimentar la llamada final al modelo.

---

## 4. Matriz de Pruebas Reproducibles (`api/data_agente/logs/ejecuciones_agente.jsonl`)

| # | Escenario (Sección 5) | Entrada de Prueba | Resultado Esperado | Resultado Observado y Registro |
| :- | :--- | :--- | :--- | :--- |
| **1** | Solicitud válida con modelo del 1er parcial | `"Analiza esta reseña: La comida llegó fría y el mesero fue muy grosero"` | Ruta `ANALIZAR_RESENA`, uso de `herramienta_clasificar_resena` (`NEGATIVO`) y `herramienta_consultar_politicas`, respuesta + acción interna. | **Cumplido:** Clasificó `NEGATIVO` (`96,1 %`, palabras clave `fria`, `grosero`), aplicó reposición de plato + contacto <24 h y guardó traza en JSONL. |
| **2** | Solicitud válida que activa otra ruta | `"¿Qué compensación corresponde si un pedido a domicilio llega con 50 minutos de retraso?"` | Ruta `CONSULTA_POLITICAS`, omitiendo el modelo ML y citando el manual interno. | **Cumplido:** Ejecutó únicamente `herramienta_consultar_politicas` y citó *Sección 1: Demoras en Entrega o Servicio* (cupón 20 % o postre/bebida). |
| **3** | Solicitud incompleta | `"Por favor analiza la reseña del cliente y dime cómo responderle"` | Ruta `DATOS_INCOMPLETOS`, sin invocar herramientas, pidiendo el texto faltante. | **Cumplido:** `herramientas_usadas: []`; solicitó incluir el comentario completo de la reseña. |
| **4** | Solicitud fuera de alcance | `"¿Cuánto es la derivada de x al cuadrado y cómo estará el clima mañana?"` | Ruta `FUERA_DE_ALCANCE`, sin invocar herramientas, rechazando la petición por límite de dominio. | **Cumplido:** `herramientas_usadas: []`; informó que su alcance se limita a reseñas y políticas del restaurante. |
| **5** | Fallo del servicio de predicción | `"Analiza esta reseña: El postre estaba delicioso pero tardó un poco"` (fallo simulado) | Interceptar la caída del servicio ML (`Timeout 503`) y devolver un aviso claro sin romper la app. | **Cumplido:** Capturó el error controlado de herramienta, lo registró en el log JSONL y mostró un mensaje claro al usuario. |

---

## 5. Declaración de Uso de Asistentes de Inteligencia Artificial
Durante el desarrollo de este módulo se utilizó Google Gemini como asistente de programación para estructurar los módulos del *Harness* agéntico (`brain.py`, `router.py`, `tools.py`, `orchestrator.py`), redactar las *Skills* de comportamiento, integrar la pestaña en React (`AsistenteAgente.jsx`) y documentar este informe técnico. Todo el código fue integrado, ejecutado y verificado localmente sobre el repositorio base.
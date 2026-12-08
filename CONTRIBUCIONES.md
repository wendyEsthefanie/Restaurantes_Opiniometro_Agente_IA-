# Contribuciones

|        Integrante           |      Rol    |   Que hizo  |
|-----------------------------|-------------|-------------|
| Sanchez Cuellar Melissa | Datos y NLP | Script de descarga y documentación del dataset Rest-Mex (`data/descargar_datos.py`, `data/README.md`). Análisis exploratorio (`notebooks/01_eda.ipynb`). Preparación del dataset limpio con `preparar_datos()` (`src/data/preparar_datos.py`). Normalización completa a partir de la versión inicial de Kelly (`src/nlp/normalizer.py`): conservar la ñ, reducir letras repetidas, quitar URLs, emojis y puntuación, y tildes por defecto. Tokenización con casos del dominio a partir de la versión inicial de Kelly (`src/nlp/tokenizer.py`): "10/10" y `$precio`. Ejemplos antes/después y justificación (`notebooks/02_normalizacion_tokenizacion.ipynb`). Pruebas del normalizador y el tokenizador (`tests/test_normalizer.py`, `tests/test_tokenizer.py`). |
| Fabiola Marioma Quispe Lero | Modelado | Estructura inicial del repositorio (`params.yaml`, `.gitignore`). Modelado: carga, limpieza y división estratificada (semilla 42), línea base, Naive Bayes y Regresión Logística con TF-IDF, validación cruzada con búsqueda de hiperparámetros, tratamiento del desbalance (submuestreo y `class_weight`), comparación de stemming contra lematización y de unigramas contra bigramas, evaluación final en la prueba (F1 macro 0,928), análisis de errores, exportación de `metrics.json` para la API, entrenamiento reproducible con un comando (`python -m src.models.train`) y pruebas del modelado. Material de estudio en `docs/material_estudio`. |
| Duran Marcelo Kelly Allison | Backend | Arquitectura de la API en FastAPI, contratos Pydantic (CU1 a CU7), procesamiento por lotes CSV, suite de pruebas con pytest, y FiltroStopWords preservando negaciones ('no', 'nunca', 'pero'). |
| Wendy | Frontend | Desarrollo completo de la interfaz web en React + Vite (`frontend/`): componentes de análisis individual y visualización de resultados (`AnalizadorResenas.jsx`, `ResultadoSentimiento.jsx`), visualización paso a paso del pipeline de NLP (`NlpPasoAPaso.jsx`), tablero comparativo de métricas de los modelos (`MetricasModelos.jsx`), manejo de estados e integración con los endpoints de FastAPI (`resultadoAnalisis.js`), y compilación/pruebas de interfaz (`npm run build`, `npm run dev`). | |


---

## Parcial Final — Módulo de Agente Inteligente (Entrega Individual)

* **Autora:** Wendy Esthefanie Mamani Villca (`@wendyEsthefanie`)
* **Fecha:** 8 de diciembre de 2026
* **Repositorio:** `Restaurantes_Opiniometro_Agente_IA-` (rama `main`)
* **Aportes realizados:**
  * **Arquitectura del Agente (`api/agent/`):** Implementación del *Harness* agéntico con `gemini-3.5-flash-lite` (`brain.py`), enrutador de intenciones de 4 rutas (`router.py`), herramientas deterministas conectadas al modelo ML del primer parcial y al manual interno (`tools.py`), y orquestación por *Prompt Chaining* (`orchestrator.py`).
  * **Skills y Base de Conocimiento:** Redacción de instrucciones de comportamiento (`gestion_resenas.md`, `consulta_politicas.md`) y manual normativo del restaurante (`politicas_restaurante.md`).
  * **Endpoint y Trazabilidad:** Exposición de `POST /api/v1/agent/run` en FastAPI y registro auditable en `api/data_agente/logs/ejecuciones_agente.jsonl` con los 5 escenarios obligatorios.
  * **Interfaz Web (`frontend/`):** Creación de la pestaña **Agente IA** (`AsistenteAgente.jsx`) con botones de prueba rápida y simulación de fallo controlado (`Timeout 503`).
  * **Documentación Técnica:** Elaboración del informe técnico breve (`docs/informe_agente.md`) y actualización de instrucciones de instalación, configuración y ejecución (`README.md`).
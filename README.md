# Opiniómetro de Restaurantes — Extensión con Agente IA (Parcial Final)

Clasificación de sentimiento (positivo / negativo) de reseñas de restaurantes en español con Naive Bayes y Regresión Logística sobre TF-IDF, extendido con un **Agente Inteligente con Harness** (`gemini-3.5-flash-lite`) para atención al cliente y consulta normativa.

* **Proyecto Base (1er Parcial):** Regresión Logística con *stemming*, unigramas + bigramas y $C = 10$ (F1 macro `0,9282` en el conjunto de prueba frente a `0,4845` de la línea base). Detalle en [`docs/resultados_experimentos.md`](docs/resultados_experimentos.md).
* **Agente IA (Parcial Final):** Documentación completa, diagrama de flujo, justificación de patrones y matriz de 5 pruebas reproducibles en [`docs/informe_agente.md`](docs/informe_agente.md).
* **Historial de Autoría:** Ver [`CONTRIBUCIONES.md`](CONTRIBUCIONES.md).

---

## Requisitos

- Python 3.12 (o superior) y Node.js 18+
- Conexión a internet para descargar recursos de NLTK/spaCy la primera vez y consultar la API de Google Gemini

## Instalación desde cero

```bash
git clone [https://github.com/wendyEsthefanie/Restaurantes_Opiniometro_Agente_IA-.git](https://github.com/wendyEsthefanie/Restaurantes_Opiniometro_Agente_IA-.git)
cd Restaurantes_Opiniometro_Agente_IA-

python -m venv .venv
source .venv/bin/activate          # En Windows: .venv\Scripts\activate

pip install -r requirements.txt
python -m nltk.downloader stopwords
python -m spacy download es_core_news_sm
```

## Entrenar el modelo del 1er Parcial (opcional si ya existe `artifacts/model.joblib`)

```bash
python -m src.models.train
```

Descarga y prepara el dataset Rest-Mex si falta, entrena el modelo de `params.yaml`, guarda el pipeline completo en `artifacts/model.joblib` y exporta `artifacts/metrics.json`.

## Configuración y Ejecución (Backend + Agente IA + Frontend)

1. **Variables de entorno (`.env` en la raíz del proyecto):**
   Crea un archivo `.env` (protegido en `.gitignore`) con tu clave de Google Gemini:
   ```env
   GEMINI_API_KEY=tu_clave_api_de_gemini
   ```

2. **Levantar la API y el Agente (FastAPI — Puerto `8000`):**
   ```bash
   uvicorn api.main:app --reload --port 8000
   ```
   Documentación interactiva (Swagger): http://127.0.0.1:8000/docs

   | Endpoint | Para qué sirve |
   |---|---|
   | `POST /api/v1/agent/run` | Ejecuta el Agente IA (Router + Tool Use + Prompt Chaining) y registra trazas |
   | `POST /api/v1/predict` | Clase, probabilidad y preprocesamiento paso a paso de una reseña |
   | `POST /api/v1/predict/csv` | Predicción de un archivo CSV con varias reseñas |
   | `POST /api/v1/predict/csv/export` | Descarga del CSV con la clase y la probabilidad agregadas |
   | `GET /api/v1/metrics` | Métricas del modelo en producción |
   | `GET /api/v1/metrics/compare` | Comparación con Naive Bayes y la línea base |
   | `GET /api/v1/health` | Estado del servicio y del modelo |

3. **Levantar el Frontend (React + Vite — Puerto `5173`):**
   En otra terminal:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   Abre http://localhost:5173/ en tu navegador y selecciona la pestaña **Agente IA**.

## Pruebas

```bash
pytest -q
```

## Estructura del Proyecto

- `api/`: backend FastAPI (`main.py`, rutas, esquemas Pydantic y servicio de predicción).
- `api/agent/`: módulo del Agente IA (`brain.py`, `router.py`, `tools.py`, `orchestrator.py`, `skills/` y `politicas_restaurante.md`).
- `api/data_agente/logs/`: registros reproducibles (`ejecuciones_agente.jsonl`) con las trazas de ejecución.
- `src/nlp/`: pipeline de NLP (normalización, tokenización, stop words que conservan negaciones, stemming y lematización).
- `src/data/`: preparación del dataset.
- `src/models/`: entrenamiento, validación cruzada, evaluación y análisis de errores.
- `frontend/`: interfaz web en React (`AsistenteAgente.jsx` y vistas del primer parcial).
- `artifacts/`: modelo entrenado (`model.joblib`) y métricas (`metrics.json`).
- `docs/`: informe técnico del agente (`informe_agente.md`) y resultados experimentales (`resultados_experimentos.md`).
- `tests/`: pruebas automatizadas.
- `params.yaml`: parámetros del experimento (semilla, TF-IDF, modelo final).

---

## Módulo Agente IA + Harness (Parcial Final)

- **Versión del proyecto base:** *Restaurantes Opiniómetro* (Primer Parcial — FastAPI + React + PLN/ML).
- **Autoría individual (Parcial Final):** Wendy Esthefanie Mamani Villca (`@wendyEsthefanie`, entrega: 8 de diciembre de 2026).
- **Informe técnico detallado:** Ver [`docs/informe_agente.md`](docs/informe_agente.md).

### Componentes del Agente (`api/agent/`)
- `brain.py`: Conexión controlada al LLM `gemini-3.5-flash-lite` con política de reintentos (*retry*).
- `router.py`: **Patrón 7 (Router y Especialistas)** — clasifica la intención en 4 rutas (`ANALIZAR_RESENA`, `CONSULTA_POLITICAS`, `DATOS_INCOMPLETOS`, `FUERA_DE_ALCANCE`).
- `tools.py`: **Patrón 1 (Tool Use)** — invoca el clasificador del primer parcial (`herramienta_clasificar_resena`) y el manual normativo (`herramienta_consultar_politicas`).
- `orchestrator.py`: **Patrón 4 (Prompt Chaining)** — encadena la salida numérica del modelo ML con las *Skills* (`api/agent/skills/`) y el manual de políticas para redactar la respuesta final.
- `api/data_agente/logs/ejecuciones_agente.jsonl`: Registro reproducible de ejecuciones y trazas.
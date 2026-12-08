"""Patrón 7: Router y Especialistas.
Clasifica la intención de la solicitud del usuario y valida si faltan datos o está fuera de alcance.
"""

import json
from typing import Dict, Any
from api.agent.brain import GeminiBrain

ROUTER_SYSTEM_PROMPT = """
Eres el enrutador (Router) de un Agente de Gestión de Reseñas y Atención al Cliente de un Restaurante.
Analiza el mensaje del usuario y clasifícalo ESTRICTAMENTE en una de estas 4 intenciones:

1. "ANALIZAR_RESENA": El usuario proporciona el texto de una opinión/reseña de un cliente para analizar su sentimiento y generar respuesta.
2. "CONSULTA_POLITICAS": El usuario pregunta sobre normas, protocolos, demoras, compensaciones o políticas internas del restaurante.
3. "DATOS_INCOMPLETOS": El usuario pide analizar/clasificar una reseña, pero NO incluyó el texto de la reseña en su mensaje.
4. "FUERA_DE_ALCANCE": El usuario pregunta sobre temas ajenos al restaurante (clima, matemáticas, programación, noticias, etc.).

Responde ÚNICAMENTE con un objeto JSON válido con este formato exacto (sin bloques markdown):
{
  "intencion": "ANALIZAR_RESENA | CONSULTA_POLITICAS | DATOS_INCOMPLETOS | FUERA_DE_ALCANCE",
  "resena_extraida": "texto exacto de la reseña si intencion es ANALIZAR_RESENA, sino null",
  "razon": "breve explicación de 1 línea de por qué se eligió esta ruta"
}
"""


def decidir_ruta(brain: GeminiBrain, mensaje_usuario: str) -> Dict[str, Any]:
    """Llama a Gemini para determinar la ruta de ejecución."""
    raw = brain.generar_respuesta(ROUTER_SYSTEM_PROMPT, mensaje_usuario, temperature=0.0)
    limpio = raw.replace("```json", "").replace("```", "").strip()
    try:
        data = json.loads(limpio)
        if "intencion" not in data:
            raise ValueError("JSON sin campo intencion")
        return data
    except Exception:
        return {
            "intencion": "FUERA_DE_ALCANCE",
            "resena_extraida": None,
            "razon": "No se pudo interpretar la intención de forma segura.",
        }
"""Orquestador principal del Agente:
- Controla límites de pasos y validación de entradas.
- Ejecuta el Patrón 7 (Router) + Patrón 1 (Tool Use) + Patrón 4 (Prompt Chaining).
- Genera un registro (log) completo y reproducible de cada ejecución.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List
from api.service import ServicioPrediccion
from api.agent.brain import GeminiBrain
from api.agent.router import decidir_ruta
from api.agent.tools import (
    cargar_skill,
    herramienta_clasificar_resena,
    herramienta_consultar_politicas,
)

LOGS_DIR = Path(__file__).resolve().parent.parent / "data_agente" / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)


class AgenteRestauranteOrchestrator:
    def __init__(self, max_pasos: int = 4):
        self.max_pasos = max_pasos
        self.brain = GeminiBrain()

    def _guardar_log(self, registro: Dict[str, Any]) -> None:
        archivo = LOGS_DIR / "ejecuciones_agente.jsonl"
        with open(archivo, "a", encoding="utf-8") as f:
            f.write(json.dumps(registro, ensure_ascii=False) + "\n")

    def ejecutar(
        self,
        mensaje_usuario: str,
        servicio: ServicioPrediccion,
        simular_fallo_modelo: bool = False,
    ) -> Dict[str, Any]:
        traza_pasos: List[Dict[str, Any]] = []
        herramientas_usadas: List[str] = []
        error_registrado = None
        prediccion_real = None

        # Validación básica de entrada (Límite de seguridad)
        if not mensaje_usuario or len(mensaje_usuario.strip()) < 3:
            return {
                "respuesta": "Por favor, escribe una solicitud válida con al menos 3 caracteres.",
                "ruta_elegida": "VALIDACION_ENTRADA",
                "herramientas_usadas": [],
                "prediccion_modelo": None,
                "traza": [{"paso": 1, "accion": "Validación rechazada por entrada vacía/corta"}],
                "error": "Entrada demasiado corta",
            }

        # PASO 1: Patrón 7 - Router y Especialistas
        decision = decidir_ruta(self.brain, mensaje_usuario)
        ruta = decision["intencion"]
        traza_pasos.append({
            "paso": 1,
            "patron": "Patrón 7: Router y Especialistas",
            "accion": f"Intención detectada -> {ruta}",
            "detalle": decision.get("razon", ""),
        })

        # RUTA 1: Solicitud incompleta
        if ruta == "DATOS_INCOMPLETOS":
            respuesta_final = (
                "Para poder analizar la reseña y redactar una respuesta, por favor incluye "
                "el texto completo del comentario del cliente en tu mensaje."
            )
            traza_pasos.append({
                "paso": 2,
                "patron": "Control de flujo",
                "accion": "Solicitud de información faltante al usuario",
            })

        # RUTA 2: Fuera de alcance
        elif ruta == "FUERA_DE_ALCANCE":
            respuesta_final = (
                "Lo siento, estoy especializado exclusivamente en el análisis de reseñas "
                "gastronómicas y consultas sobre políticas de atención de este restaurante."
            )
            traza_pasos.append({
                "paso": 2,
                "patron": "Guardrail / Límite de dominio",
                "accion": "Solicitud rechazada por estar fuera del alcance",
            })

        # RUTA 3: Consulta documental (Patrón 4: Prompt Chaining con Manual)
        elif ruta == "CONSULTA_POLITICAS":
            # Eslabón 1: Tool Use para recuperar manual
            manual = herramienta_consultar_politicas(mensaje_usuario)
            herramientas_usadas.append("herramienta_consultar_politicas")
            traza_pasos.append({
                "paso": 2,
                "patron": "Patrón 1: Tool Use",
                "accion": "Recuperación del manual de políticas del restaurante",
            })

            # Eslabón 2: Prompt Chaining (LLM redacta citando sección usando la Skill)
            skill_politicas = cargar_skill("consulta_politicas")
            prompt_cadena = (
                f"MANUAL DE POLÍTICAS:\n{manual}\n\n"
                f"PREGUNTA DEL USUARIO:\n{mensaje_usuario}"
            )
            respuesta_final = self.brain.generar_respuesta(skill_politicas, prompt_cadena)
            traza_pasos.append({
                "paso": 3,
                "patron": "Patrón 4: Prompt Chaining",
                "accion": "Redacción de respuesta fundamentada con Skill consulta_politicas",
            })

        # RUTA 4: Análisis de Reseña (Patrón 1: Tool Use ML + Patrón 4: Prompt Chaining)
        elif ruta == "ANALIZAR_RESENA":
            texto_a_evaluar = decision.get("resena_extraida") or mensaje_usuario
            try:
                # Eslabón 1: Invocar el modelo real del 1er parcial
                prediccion_real = herramienta_clasificar_resena(
                    texto_a_evaluar,
                    servicio=servicio,
                    simular_fallo=simular_fallo_modelo,
                )
                herramientas_usadas.append("herramienta_clasificar_resena")
                traza_pasos.append({
                    "paso": 2,
                    "patron": "Patrón 1: Tool Use (Modelo 1er Parcial)",
                    "accion": f"Clasificación real: {prediccion_real['clase'].upper()} ({prediccion_real['confianza_porcentaje']}%)",
                    "detalle": prediccion_real,
                })

                # Eslabón 2: Si es negativo, recuperar políticas para compensación
                contexto_politicas = ""
                if prediccion_real["clase"] == "negativo":
                    manual = herramienta_consultar_politicas(texto_a_evaluar)
                    herramientas_usadas.append("herramienta_consultar_politicas")
                    contexto_politicas = f"\nMANUAL DE POLÍTICAS APLICABLE:\n{manual}\n"
                    traza_pasos.append({
                        "paso": 3,
                        "patron": "Patrón 4: Prompt Chaining (Paso intermedio)",
                        "accion": "Sentimiento negativo detectado -> Se adjunta manual de compensaciones",
                    })

                # Eslabón 3: Redactar respuesta final usando la Skill de gestión de reseñas
                skill_resenas = cargar_skill("gestion_resenas")
                prompt_final = (
                    f"RESEÑA DEL CLIENTE: \"{texto_a_evaluar}\"\n"
                    f"RESULTADO DEL CLASIFICADOR ML:\n"
                    f"- Sentimiento: {prediccion_real['clase']}\n"
                    f"- Confianza: {prediccion_real['confianza_porcentaje']}%\n"
                    f"- Palabras clave detectadas: {', '.join(prediccion_real['palabras_clave'])}\n"
                    f"{contexto_politicas}"
                )
                respuesta_final = self.brain.generar_respuesta(skill_resenas, prompt_final)
                traza_pasos.append({
                    "paso": len(traza_pasos) + 1,
                    "patron": "Patrón 4: Prompt Chaining (Síntesis final)",
                    "accion": "Generación de respuesta al cliente y acción interna con Skill gestion_resenas",
                })

            except Exception as exc:
                error_registrado = str(exc)
                traza_pasos.append({
                    "paso": 2,
                    "patron": "Manejo de fallos (Tool Use)",
                    "accion": "Fallo capturado en el servicio de predicción",
                    "detalle": error_registrado,
                })
                respuesta_final = (
                    "En este momento el servicio de clasificación de sentimientos no está disponible "
                    "debido a un problema técnico interno. Por favor, intenta analizar la reseña nuevamente en unos minutos."
                )
        else:
            respuesta_final = "No se pudo procesar la solicitud."

        resultado_completo = {
            "timestamp": datetime.now().isoformat(),
            "entrada_usuario": mensaje_usuario,
            "ruta_elegida": ruta,
            "herramientas_usadas": herramientas_usadas,
            "prediccion_modelo": prediccion_real,
            "respuesta": respuesta_final,
            "traza": traza_pasos,
            "error": error_registrado,
        }
        self._guardar_log(resultado_completo)
        return resultado_completo
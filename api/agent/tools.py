"""Herramientas (Tools) ejecutables por el agente."""

from pathlib import Path
from typing import Dict, Any
from api.service import ServicioPrediccion

BASE_DIR = Path(__file__).resolve().parent.parent
POLITICAS_PATH = BASE_DIR / "data_agente" / "politicas_restaurante.md"
SKILLS_DIR = BASE_DIR / "agent" / "skills"


def cargar_skill(nombre_skill: str) -> str:
    """Lee el archivo Markdown de una Skill."""
    ruta = SKILLS_DIR / f"{nombre_skill}.md"
    if not ruta.exists():
        return ""
    return ruta.read_text(encoding="utf-8")


def herramienta_clasificar_resena(
    texto_resena: str,
    servicio: ServicioPrediccion,
    simular_fallo: bool = False,
) -> Dict[str, Any]:
    """Tool 1: Ejecuta el modelo real del primer parcial (TF-IDF + Regresión Logística)."""
    if simular_fallo:
        raise RuntimeError("Error simulado: El servicio de predicción ML no responde (Timeout 503).")

    if servicio is None:
        raise RuntimeError("El servicio de predicción no está inicializado en memoria.")

    resultado = servicio.predecir(texto_resena)

    palabras = []
    if resultado.palabras_clave:
        palabras = [p.palabra for p in resultado.palabras_clave[:5]]

    return {
        "clase": resultado.clase,
        "probabilidad": round(resultado.probabilidad, 4),
        "confianza_porcentaje": resultado.confianza_porcentaje,
        "modelo_usado": resultado.modelo_usado,
        "tiempo_ms": resultado.tiempo_ms,
        "palabras_clave": palabras,
    }


def herramienta_consultar_politicas(consulta: str) -> str:
    """Tool 2: Recupera el manual de políticas del restaurante (Recuperación documental)."""
    if not POLITICAS_PATH.exists():
        return "No se encontró el manual de políticas del restaurante."
    return POLITICAS_PATH.read_text(encoding="utf-8")
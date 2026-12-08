"""Router FastAPI para exponer el Agente de IA."""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

from api.service import ServicioPrediccion
from api.dependencies import obtener_servicio_prediccion
from api.agent.orchestrator import AgenteRestauranteOrchestrator

router = APIRouter(prefix="/agent", tags=["Agente IA"])


class AgenteRequest(BaseModel):
    mensaje: str = Field(..., description="Solicitud o reseña enviada por el usuario.")
    simular_fallo: bool = Field(
        default=False,
        description="Permite probar el escenario 5 (fallo controlado del servicio de predicción).",
    )


class AgenteResponse(BaseModel):
    timestamp: str
    entrada_usuario: str
    ruta_elegida: str
    herramientas_usadas: List[str]
    prediccion_modelo: Optional[Dict[str, Any]] = None
    respuesta: str
    traza: List[Dict[str, Any]]
    error: Optional[str] = None


@router.post(
    "/run",
    response_model=AgenteResponse,
    status_code=status.HTTP_200_OK,
    summary="Ejecutar el Agente de Gestión de Reseñas",
)
def ejecutar_agente(
    request: AgenteRequest,
    servicio: ServicioPrediccion = Depends(obtener_servicio_prediccion),
) -> AgenteResponse:
    try:
        orquestador = AgenteRestauranteOrchestrator(max_pasos=4)
        resultado = orquestador.ejecutar(
            mensaje_usuario=request.mensaje,
            servicio=servicio,
            simular_fallo_modelo=request.simular_fallo,
        )
        return AgenteResponse(**resultado)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(ve))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error inesperado en el agente: {str(e)}",
        )
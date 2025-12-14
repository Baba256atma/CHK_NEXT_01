from __future__ import annotations

from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.models.chakra import Chakra, ChakraInstruction
from app.services.chakra_service import ChakraService
from app.schemas.chakra import ChakraFieldResponse, ChakraShapeConfig

router = APIRouter(prefix="/chakras", tags=["chakras"])

# This will be set from main.py
_chakra_service: ChakraService | None = None


def configure(service: ChakraService) -> None:
    """
    Called from main.py to inject the ChakraService instance.
    """
    global _chakra_service
    _chakra_service = service


def get_chakra_service() -> ChakraService:
    """
    FastAPI dependency that returns the configured service.
    """
    if _chakra_service is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="ChakraService is not configured",
        )
    return _chakra_service


@router.get("/field", response_model=ChakraFieldResponse)
def get_field(
    request: Request,
    service: ChakraService = Depends(get_chakra_service),
):
    """
    Return all chakras (for visualization).

    Response:
    {
      "chakras": [ ... Chakra objects ... ]
    }
    """
    def to_shape_config(chakra: Chakra) -> ChakraShapeConfig:
        """
        Normalize Chakra dataclass into the camelCased shape the frontend expects.
        """
        return ChakraShapeConfig(
            id=chakra.id,
            chakraId=chakra.chakra_id,
            shape=chakra.shape,
            position=chakra.position,
            color=chakra.color,
            radius=chakra.radius,
            width=chakra.width,
            height=chakra.height,
            depth=chakra.depth,
            wobble=chakra.wobble,
            visible=chakra.visible,
            intensity=chakra.intensity,
            pulse=chakra.pulse,
            glow=chakra.glow,
            sparkles=chakra.sparkles,
            sparkleIntensity=chakra.sparkle_intensity,
            aura=chakra.aura,
            auraStrength=chakra.aura_strength,
        )

    user_id = request.session.get("user_id")
    chakras = [to_shape_config(chakra) for chakra in service.get_all(user_id)]
    return {"chakras": chakras}


@router.post("/apply", response_model=Dict[str, List[Chakra]])
def apply_instruction(
    instruction: ChakraInstruction,
    request: Request,
    service: ChakraService = Depends(get_chakra_service),
):
    """
    Apply a ChakraInstruction (list of actions) and return updated chakras.

    The frontend or ChatService can send something like:

    {
      "actions": [
        {"id": "heart_main", "color": "#00ff99", "intensity": 0.9},
        {"id": "third_eye_main", "visible": true}
      ],
      "reason": "User asked to activate heart and third eye."
    }
    """
    user_id = request.session.get("user_id")
    updated = service.apply_instruction(instruction, user_id)
    return {"chakras": updated}

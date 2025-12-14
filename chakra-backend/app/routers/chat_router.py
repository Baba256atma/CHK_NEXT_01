from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field

from app.models.chakra import Chakra, ChakraInstruction
from app.schemas.chakra import ChakraAction, ChakraShapeConfig
from app.services.chat_service import ChatService
from app.services.chakra_service import ChakraService

router = APIRouter(prefix="/chat", tags=["chat"])

_chat_service: ChatService | None = None
_chakra_service: ChakraService | None = None


def configure(chat_service: ChatService, chakra_service: ChakraService) -> None:
    """
    Called from main.py to inject the shared service instances.
    """
    global _chat_service, _chakra_service
    _chat_service = chat_service
    _chakra_service = chakra_service


def get_chat_service() -> ChatService:
    if _chat_service is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="ChatService is not configured",
        )
    return _chat_service


def get_chakra_service() -> ChakraService:
    if _chakra_service is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="ChakraService is not configured for chat router",
        )
    return _chakra_service


class ChatRequest(BaseModel):
    text: Optional[str] = None
    chakraId: Optional[str] = None
    persona: Optional[str] = None  # e.g., "spiritual_coach" | "character_creator"
    user_id: Optional[str] = None


class ChatResponse(BaseModel):
    messageForUser: str
    reply: Optional[str] = None
    actions: List[ChakraAction] = Field(default_factory=list)
    chakras: List[ChakraShapeConfig] = Field(default_factory=list)


@router.post("", response_model=ChatResponse)
@router.post("/", response_model=ChatResponse)
def chat(
    request: Request,
    payload: ChatRequest,
    chat_service: ChatService = Depends(get_chat_service),
    chakra_service: ChakraService = Depends(get_chakra_service),
):
    """
    Main chat endpoint.

    1) Use ChatService to analyze the user's text and build a ChakraInstruction.
    2) Apply that instruction to the ChakraField via ChakraService.
    3) Return a message for the user, the actions, and the updated chakras.
    """
    # Prefer session cookie; fall back to explicit user_id for compatibility.
    user_id = request.session.get("user_id") or payload.user_id
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Please register or login first.",
        )

    instruction: ChakraInstruction = chat_service.analyze(payload.text or "")

    # Optional: persona/chakraId tweak to message
    if payload.chakraId:
        persona = payload.persona or "spiritual_coach"
        persona_msg = f"As your {persona.replace('_', ' ')}, I am focusing on {payload.chakraId}."
        setattr(instruction, "reply", persona_msg)
        setattr(instruction, "messageForUser", persona_msg)

    updated: List[Chakra] = chakra_service.apply_instruction(
        instruction, user_id
    )

    # Prefer reply/messageForUser from the instruction, fall back to reason or a generic message.
    message_for_user = (
        getattr(instruction, "reply", None)
        or getattr(instruction, "messageForUser", None)
        or getattr(instruction, "reason", None)
        or "I have adjusted your chakras based on your message."
    )

    def to_shape_config(chakra: Chakra) -> ChakraShapeConfig:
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

    def serialize_action(action) -> ChakraAction:
        if hasattr(action, "model_dump"):
            data = action.model_dump()
        elif hasattr(action, "__dict__"):
            data = action.__dict__
        else:
            data = dict(action)
        return ChakraAction(**data)

    return ChatResponse(
        messageForUser=message_for_user,
        reply=message_for_user,
        actions=[serialize_action(a) for a in instruction.actions],
        chakras=[to_shape_config(ch) for ch in updated],
    )

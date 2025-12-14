from typing import List, Literal, Optional, Tuple
from pydantic import BaseModel

ChakraId = Literal["root", "sacral", "solar_plexus", "heart", "throat", "third_eye", "crown"]

ShapeType = Literal["sphere", "tube", "ring", "box", "custom"]


class ChakraShapeConfig(BaseModel):
    id: str
    chakraId: ChakraId
    shape: ShapeType
    position: Tuple[float, float, float]
    color: str
    radius: Optional[float] = None
    width: Optional[float] = None
    height: Optional[float] = None
    depth: Optional[float] = None
    wobble: Optional[bool] = False
    visible: Optional[bool] = True
    intensity: Optional[float] = 1.0
    pulse: Optional[bool] = False
    glow: Optional[bool] = False
    sparkles: Optional[bool] = False
    sparkleIntensity: Optional[float] = None
    aura: Optional[bool] = False
    auraStrength: Optional[float] = None


class ChakraAction(BaseModel):
    id: str
    color: Optional[str] = None
    visible: Optional[bool] = None
    intensity: Optional[float] = None
    wobble: Optional[bool] = None
    pulse: Optional[bool] = None
    glow: Optional[bool] = None
    sparkles: Optional[bool] = None
    sparkleIntensity: Optional[float] = None
    aura: Optional[bool] = None
    auraStrength: Optional[float] = None


class ChakraInstruction(BaseModel):
    actions: List[ChakraAction]
    messageForUser: Optional[str] = None
    reply: Optional[str] = None
    reason: Optional[str] = None


class ChakraFieldResponse(BaseModel):
    chakras: List[ChakraShapeConfig]

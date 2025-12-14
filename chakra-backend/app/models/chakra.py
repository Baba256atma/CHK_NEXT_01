from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Literal, Optional, Tuple

# -------------------------------------------------------------------
# Basic identifiers
# -------------------------------------------------------------------

ChakraId = Literal[
    "root",
    "sacral",
    "solar_plexus",
    "heart",
    "throat",
    "third_eye",
    "crown",
]

# You can extend this as you add new frontend shapes
ShapeType = Literal[
    "sphere",
    "box",
    "diamond",
    "tube",
    "ring",
    "custom",
]


# -------------------------------------------------------------------
# Core Chakra models
# -------------------------------------------------------------------

@dataclass
class Chakra:
    """
    Core chakra object.

    This single class is used for ALL shapes. The frontend decides how to
    render based on the `shape` field and the available fields such as
    radius, width/height/depth, color, etc.
    """

    id: str                     # unique id in the field (e.g. "heart_main")
    chakra_id: ChakraId         # logical chakra name ("heart", "root", ...)
    name: str                   # human-readable label ("Heart Chakra")

    # Which Three.js / React shape to use
    shape: ShapeType

    # Position in 3D space
    position: Tuple[float, float, float]

    # Base visual appearance
    color: str
    radius: float = 1.0         # used by sphere / diamond / many radial shapes

    # Optional box-like dimensions, if needed
    width: Optional[float] = None
    height: Optional[float] = None
    depth: Optional[float] = None

    # Animation / visibility flags
    wobble: bool = False
    visible: bool = True
    pulse: bool = False
    glow: bool = False
    sparkles: bool = False
    sparkle_intensity: Optional[float] = None
    aura: bool = False
    aura_strength: Optional[float] = None

    # General intensity (0–1) used by glow, opacity, etc.
    intensity: float = 1.0


@dataclass
class MixedChakra(Chakra):
    """
    Mixed chakra built from one or more base chakras.
    For example, a secondary or combined center.
    """

    parents: Optional[List[ChakraId]] = None
    animation_state: str = "idle"


# -------------------------------------------------------------------
# Instruction models (used by AI / chat responses)
# -------------------------------------------------------------------

@dataclass
class ChakraAction:
    """
    A single update action applied to one chakra in the field.

    - id: which chakra (matches Chakra.id)
    - color: new color, if provided
    - visible: toggle visibility, if provided
    - intensity: new intensity (0–1), if provided
    - wobble: whether it should wobble (move), if provided
    - pulse: whether to pulse, if provided
    - glow: toggle glow, if provided
    - sparkles: toggle sparkles, if provided
    - sparkle_intensity: sparkle strength, if provided
    - aura: toggle aura bloom flag, if provided
    - aura_strength: aura multiplier, if provided
    """

    id: str
    color: Optional[str] = None
    visible: Optional[bool] = None
    intensity: Optional[float] = None
    wobble: Optional[bool] = None
    pulse: Optional[bool] = None
    glow: Optional[bool] = None
    sparkles: Optional[bool] = None
    sparkle_intensity: Optional[float] = None
    aura: Optional[bool] = None
    aura_strength: Optional[float] = None


@dataclass
class ChakraInstruction:
    """
    A group of actions returned from the AI / backend logic.

    Example JSON:

    {
      "actions": [
        {"id": "heart_main", "color": "#00ff99", "intensity": 0.9},
        {"id": "third_eye_main", "visible": true}
      ],
      "reason": "User asked to activate heart and third eye."
    }
    """

    actions: List[ChakraAction]
    reason: Optional[str] = None
    source: Optional[str] = None


# Type alias so Pylance is happy and we can extend later if needed.
ChakraInstructionLike = ChakraInstruction


# -------------------------------------------------------------------
# Chakra field container
# -------------------------------------------------------------------

class ChakraField:
    """
    Holds all chakras (7 main + future mixed) and applies updates.
    """

    def __init__(self, chakras: List[Chakra]):
        # internal lookup by chakra.id
        self._chakras: Dict[str, Chakra] = {c.id: c for c in chakras}

    def list_all(self) -> List[Chakra]:
        """Return all chakras (main + mixed)."""
        return list(self._chakras.values())

    def list_main(self) -> List[Chakra]:
        """Return only the 7 main chakras."""
        return [
            c
            for c in self._chakras.values()
            if c.chakra_id
            in ("root", "sacral", "solar_plexus", "heart", "throat", "third_eye", "crown")
        ]

    def get(self, chakra_id: str) -> Optional[Chakra]:
        """
        Get a chakra by its internal id.
        NOTE: This uses `c.id`, not `chakra_id`. You can adjust if needed.
        """
        return self._chakras.get(chakra_id)

    def apply_instruction(self, instruction: ChakraInstructionLike) -> None:
        """
        Apply a set of actions (usually from the chatbot / AI) to the field.

        Safely clamps intensity between 0 and 1.
        Ignores actions for chakras that are not present.
        """
        def get_attr(obj, *names):
            for name in names:
                if hasattr(obj, name):
                    value = getattr(obj, name)
                    if value is not None:
                        return value
            return None

        for action in instruction.actions:
            chakra = self._chakras.get(action.id)
            if not chakra:
                # No chakra with that id; skip silently
                continue

            if action.color is not None:
                chakra.color = action.color

            visible = get_attr(action, "visible")
            if visible is not None:
                chakra.visible = visible

            intensity = get_attr(action, "intensity")
            if intensity is not None:
                chakra.intensity = max(0.0, min(2.0, intensity))

            wobble = get_attr(action, "wobble")
            if wobble is not None:
                chakra.wobble = wobble

            pulse = get_attr(action, "pulse")
            if pulse is not None:
                chakra.pulse = pulse

            glow = get_attr(action, "glow")
            if glow is not None:
                chakra.glow = glow

            sparkles = get_attr(action, "sparkles")
            if sparkles is not None:
                chakra.sparkles = sparkles

            sparkle_intensity = get_attr(action, "sparkle_intensity", "sparkleIntensity")
            if sparkle_intensity is not None:
                chakra.sparkle_intensity = sparkle_intensity

            aura = get_attr(action, "aura")
            if aura is not None:
                chakra.aura = aura

            aura_strength = get_attr(action, "aura_strength", "auraStrength")
            if aura_strength is not None:
                chakra.aura_strength = aura_strength

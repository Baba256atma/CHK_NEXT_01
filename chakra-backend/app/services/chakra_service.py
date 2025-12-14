from __future__ import annotations

from copy import deepcopy
from typing import Dict, List, Optional

from app.models.chakra import (
    Chakra,
    ChakraField,
    ChakraInstruction,
    ChakraInstructionLike,
)


class ChakraService:
    """
    High-level API around ChakraField.

    - holds a ChakraField (7 main + mixed)
    - returns lists of chakras for frontend
    - applies instructions coming from the chatbot / AI
    """

    def __init__(self, field: ChakraField):
        # base field used to clone per-user fields
        self._base_field = field
        self._fields: Dict[str, ChakraField] = {"default": field}

    def _clone_base_field(self) -> ChakraField:
        """
        Create a deep copy of the base field so each user gets isolated state.
        """
        return ChakraField([deepcopy(ch) for ch in self._base_field.list_all()])

    def _get_field(self, user_id: Optional[str] = None) -> ChakraField:
        """
        Get (or lazily create) the ChakraField for a given user id.
        """
        key = user_id or "default"
        if key not in self._fields:
            self._fields[key] = self._clone_base_field()
        return self._fields[key]

    # ---------- READ METHODS ----------

    def get_all(self, user_id: Optional[str] = None) -> List[Chakra]:
        """Return all chakras (main + mixed)."""
        return self._get_field(user_id).list_all()

    def get_main(self, user_id: Optional[str] = None) -> List[Chakra]:
        """Return only the 7 main chakras."""
        return self._get_field(user_id).list_main()

    # ---------- APPLY METHODS ----------

    def apply_instruction(
        self, instruction: ChakraInstructionLike, user_id: Optional[str] = None
    ) -> List[Chakra]:
        """
        Apply an instruction to the field and return the updated chakras.
        """
        field = self._get_field(user_id)
        field.apply_instruction(instruction)
        return field.list_all()

    def apply_actions(
        self,
        actions: ChakraInstruction | ChakraInstructionLike,
        user_id: Optional[str] = None,
    ) -> List[Chakra]:
        """
        A convenience alias if you want to call this using
        a ChakraInstruction object directly.
        """
        field = self._get_field(user_id)
        field.apply_instruction(actions)
        return field.list_all()

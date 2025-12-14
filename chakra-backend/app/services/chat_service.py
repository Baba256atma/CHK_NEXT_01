from app.schemas.chakra import ChakraAction, ChakraInstruction
from app.services.chat_logic import build_actions_for_text


class ChatService:
    """
    Placeholder rule-based chat. Later can call OpenAI, etc.
    """

    def analyze(self, message: str) -> ChakraInstruction:
        """
        Simple rule-based brain that maps keywords to chakra animation actions.
        Returns both a reply/message and an actions list that the frontend can merge.
        """
        result = build_actions_for_text(message)

        actions = [ChakraAction(**action) for action in result.get("actions", [])]
        reply = result.get("reply") or "I am listening. Tell me more about how you feel."

        return ChakraInstruction(
            reply=reply,
            messageForUser=reply,
            actions=actions,
        )

from __future__ import annotations

from typing import Dict, List

from app.services.chakra_knowladge import CHAKRA_KEYWORDS


def analyze_text_to_chakras(text: str) -> List[str]:
    """
    Lightweight keyword scorer that flags chakras mentioned in the text.
    Returns a list of chakra ids sorted by descending match count.
    """
    text_low = text.lower()
    scores: Dict[str, int] = {chakra_id: 0 for chakra_id in CHAKRA_KEYWORDS.keys()}

    for chakra_id, keywords in CHAKRA_KEYWORDS.items():
        for kw in keywords:
            if kw in text_low:
                scores[chakra_id] += 1

    sorted_ids = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [cid for cid, score in sorted_ids if score > 0]


def build_actions_for_text(text: str) -> Dict:
    """
    Build a reply and a list of chakra actions based on simple keyword matches.
    This can later be replaced or augmented with GPT while keeping the same shape.
    """
    active_chakras = analyze_text_to_chakras(text)

    if not active_chakras:
        return {
            "reply": "I am listening. Tell me more about how you feel.",
            "actions": [],
        }

    actions = []
    for cid in active_chakras:
        actions.append(
            {
                "id": cid,
                "glow": True,
                "pulse": True,
                "sparkles": True,
                "sparkleIntensity": 1.2,
                "intensity": 1.2,
            }
        )

    reply = "I have highlighted the chakras related to what you shared."
    return {
        "reply": reply,
        "actions": actions,
    }

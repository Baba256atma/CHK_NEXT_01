from app.models.chakra import Chakra, ChakraField


def test_apply_instruction():
    chakra = Chakra(
        id="heart",
        chakra_id="heart",
        name="Heart Chakra",
        shape="sphere",
        position=(0.0, 0.0, 0.0),
        color="#000000",
    )
    field = ChakraField([chakra])

    class Instruction:
        def __init__(self):
            self.actions = [
                type("A", (), {"id": "heart", "color": "#ffffff", "visible": True, "intensity": 0.5})()
            ]

    field.apply_instruction(Instruction())
    updated = field.get("heart")
    assert updated.color == "#ffffff"
    assert updated.visible is True
    assert updated.intensity == 0.5

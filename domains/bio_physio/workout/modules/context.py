from enum import Enum

class Context(Enum):
    HOME = "HOME"
    PARK = "PARK"
    GYM = "GYM"

class ContextManager:
    def __init__(self):
        self.definitions = {
            Context.HOME: {
                "constraint": "Small space",
                "assets": ["Wall", "Floor", "Furniture"],
                "banned": ["Pull-up Bar", "Heavy Weights", "Sprints"]
            },
            Context.PARK: {
                "constraint": "Weather dependent",
                "assets": ["Pull-up Bar", "Open Ground", "Parallel Bars"],
                "banned": ["Heavy Weights", "Machines"]
            },
            Context.GYM: {
                "constraint": "None",
                "assets": ["Barbells", "Dumbbells", "Machines", "Cables", "Bench"],
                "banned": []
            }
        }

    def get_context_from_user(self, ui):
        """
        Prompt user for training context via the shared InputHandler.
        """
        options = [
            ("HOME  - Wall, Floor, Sliders", Context.HOME),
            ("PARK  - Pull-up Bar, Open Space", Context.PARK),
            ("GYM   - Machines, Free Weights", Context.GYM)
        ]
        selection = ui.prompt_list(
            "Where are we training today?",
            [label for label, _ in options]
        )
        for label, ctx in options:
            if label == selection:
                return ctx
        return Context.HOME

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

    def get_context_from_user(self):
        """
        Simulates a UI prompt to get the training context.
        In a real app, this would be a button selection.
        For now, we default to HOME if input is invalid, but allow override.
        """
        print("\nWhere are we training today?")
        print("1. HOME (Wall, Floor, Sliders)")
        print("2. PARK (Bar, Grass, Open Space)")
        print("3. GYM  (Weights, Machines)")
        
        choice = input("Select Context [1-3]: ").strip()
        
        if choice == "1":
            return Context.HOME
        elif choice == "2":
            return Context.PARK
        elif choice == "3":
            return Context.GYM
        else:
            print("Invalid selection. Defaulting to HOME.")
            return Context.HOME

class Nutritionist:
    def __init__(self):
        self.tips = {
            "HIIT": {
                "PRE": "Fast-acting carbs (Fruit/Honey) 30m before.",
                "POST": "High EPOC session detected. Cortisol will be high. Ingest Vitamin C and Carbs immediately post-workout."
            },
            "STRENGTH": {
                "PRE": "Caffeine + Salt for neural drive.",
                "POST": "Protein synthesis window is open. 30g Protein + Slow Carbs."
            },
            "RECOVERY": {
                "PRE": "Hydration focus. Electrolytes.",
                "POST": "Lower carb intake today. Focus on high protein and healthy fats."
            }
        }

    def get_advice(self, intensity_type):
        """
        Returns a dictionary with PRE and POST advice.
        intensity_type: "HIIT", "STRENGTH", "RECOVERY"
        """
        # Default to Strength if unknown
        return self.tips.get(intensity_type, self.tips["STRENGTH"])

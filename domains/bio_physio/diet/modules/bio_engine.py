from typing import Dict, Tuple

class BioEngine:
    # User Profile Constants (as per requirements)
    USER_PROFILE = {
        "gender": "Male",
        "age": 28,
        "height_cm": 175,
        "weight_kg": 75
    }

    @staticmethod
    def calculate_tdee(activity_level: str) -> int:
        """
        Calculates Total Daily Energy Expenditure (TDEE) using Mifflin-St Jeor formula.
        """
        p = BioEngine.USER_PROFILE
        # Mifflin-St Jeor Equation for Men
        bmr = (10 * p["weight_kg"]) + (6.25 * p["height_cm"]) - (5 * p["age"]) + 5
        
        # Activity Multipliers
        multipliers = {
            "SEDENTARY": 1.2,      # Sedentary/Rest Day
            "REST_DAY": 1.2,
            "LIGHT": 1.375,        # Light Active (Yoga/Walk)
            "ACTIVE": 1.55,        # Moderate (Strength)
            "POST_HIIT": 1.725,    # Heavy (HIIT/Sparring) - Using this for HIIT context
            "HEAVY": 1.725
        }
        
        multiplier = multipliers.get(activity_level, 1.2)
        return int(bmr * multiplier)

    @staticmethod
    def get_macro_targets(goal: str, tdee: int) -> Dict[str, int]:
        """
        Returns target Protein, Fats, Carbs based on goal.
        Goals: MAINTENANCE, CUT, BULK
        """
        weight_kg = BioEngine.USER_PROFILE["weight_kg"]
        
        # Calorie Adjustment
        if goal == "CUT":
            target_calories = int(tdee * 0.85)
        elif goal == "BULK":
            target_calories = int(tdee * 1.10)
        else: # MAINTENANCE
            target_calories = int(tdee * 1.0)

        # Macro Split
        # Protein: 2g/kg
        protein_g = int(2 * weight_kg)
        protein_cals = protein_g * 4

        # Fats: 0.8g/kg
        fats_g = int(0.8 * weight_kg)
        fats_cals = fats_g * 9

        # Carbs: Remainder
        remaining_cals = target_calories - (protein_cals + fats_cals)
        carbs_g = max(0, int(remaining_cals / 4))

        return {
            "calories": target_calories,
            "protein": protein_g,
            "fats": fats_g,
            "carbs": carbs_g
        }

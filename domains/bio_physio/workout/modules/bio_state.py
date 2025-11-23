from datetime import datetime

class BioSensor:
    def __init__(self, ui):
        self.ui = ui

    def collect_data(self):
        self.ui.clear()
        self.ui.header("SYSTEM CALIBRATION")

        # 1. Physiology
        sleep = self.ui.prompt_int("Sleep Quality (1-10)", 1, 10)
        nutrition = self.ui.prompt_int("Nutrition Quality (1-10)", 1, 10)
        soreness = self.ui.prompt_checkbox(
            "Soreness Locations (enter comma-separated numbers, blank for none)",
            ["Chest/Triceps", "Back/Biceps", "Legs", "Core", "Full Body"]
        )

        # 2. Psychology / CNS
        stress = self.ui.prompt_int("Mental Stress / Cortisol (1-10)", 1, 10)

        # 3. Holistic Check
        meditation = self.ui.prompt_list("Did you meditate today?", ["Yes", "No"])

        return {
            "sleep": sleep,
            "nutrition": nutrition,
            "soreness": soreness, # List of strings
            "stress": stress,
            "meditation": meditation == "Yes",
            "timestamp": datetime.now().isoformat()
        }

    def calculate_readiness(self, bio_data):
        """
        Calculates a CNS Capacity score (1-20).
        Logic:
        - Sleep is foundational.
        - Stress subtracts from capacity.
        - Nutrition buffers stress.
        """
        sleep = bio_data['sleep']
        stress = bio_data['stress']
        nutrition = bio_data['nutrition']
        
        # Base Score from Sleep (0-10)
        score = sleep
        
        # Stress Penalty (High stress reduces capacity)
        # If stress is 10, penalty is 5. If stress is 1, penalty is 0.5.
        stress_penalty = stress * 0.5
        score -= stress_penalty
        
        # Nutrition Buffer (Good food aids recovery)
        # If nutrition is 10, bonus is 2.
        nutrition_bonus = nutrition * 0.2
        score += nutrition_bonus
        
        # Soreness Penalty
        sore_list = bio_data.get('soreness', [])
        if "Full Body" in sore_list:
            score -= 3
        else:
            # -0.5 per sore area
            score -= (len(sore_list) * 0.5)
            
        # Normalize to roughly 1-10 scale for easier logic downstream, but keep float precision
        # Max possible: 10 - 0.5 + 2 = 11.5
        # Min possible: 1 - 5 + 0.2 - 3 = -6.8 -> Clamp to 1
        
        final_score = max(1, score + 5) # Shift baseline up so 5 is neutral
        
        # Cap at 10 for simplicity in Engine logic, or let it float?
        # Let's clamp 1-10
        final_score = max(1, min(10, final_score))
        
        return final_score

    def detect_sympathetic_overdrive(self, bio_data):
        """
        Returns True if user is in 'Fight or Flight' mode.
        """
        return bio_data['stress'] > 7

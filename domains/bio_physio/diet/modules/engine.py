import json
import random
from typing import List, Dict
from .context import get_context_score
from .inventory_mgr import InventoryManager
from .bio_engine import BioEngine
from .chef import Chef

class DietEngine:
    def __init__(self, food_db_path: str, recipes_path: str, inventory_mgr: InventoryManager):
        self.food_db_path = food_db_path
        self.recipes_path = recipes_path
        self.inventory_mgr = inventory_mgr
        self.food_db = self._load_food_db()
        self.chef = Chef(recipes_path)

    def _load_food_db(self) -> List[Dict]:
        try:
            with open(self.food_db_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return []

    def generate_daily_plan(self, weather: str, activity: str, goal: str = "MAINTENANCE") -> Dict:
        """
        Generates a full daily plan including TDEE targets and meal suggestions.
        """
        # 1. Calculate Bio-Metrics
        tdee = BioEngine.calculate_tdee(activity)
        targets = BioEngine.get_macro_targets(goal, tdee)
        
        # 2. Get Inventory
        inventory = self.inventory_mgr.get_all_items()
        
        # 3. Generate Meals
        plan = {
            "targets": targets,
            "meals": {}
        }
        
        meal_types = ["BREAKFAST", "LUNCH", "DINNER"]
        context_tags = [weather]
        
        # Activity Context Logic
        if activity == "POST_HIIT":
            context_tags.append("POST_WORKOUT")
        
        for m_type in meal_types:
            # Get recipe matches
            matches = self.chef.match_recipes(inventory, context_tags, meal_type=m_type)
            
            if matches:
                # Pick top match, but prioritize 100% match if available, else highest score
                # The chef.match_recipes already sorts by score (which includes match %)
                best_match = matches[0]
                recipe = best_match["recipe"]
                
                # Allow partial match if score is decent (e.g. > 60% match or high context score)
                # For now, we take the best match provided it has at least some relevance.
                
                source_str = "Inventory"
                if best_match["match_percent"] < 100:
                    missing_str = ", ".join(best_match['missing'])
                    source_str = f"Missing: {missing_str}"

                plan["meals"][m_type] = {
                    "dish": recipe["name"],
                    "type": "RECIPE",
                    "calories": self._estimate_calories(recipe),
                    "macros": recipe.get("macros", {}),
                    "source": source_str,
                    "match_percent": best_match["match_percent"],
                    "missing": best_match["missing"], # Explicitly pass missing list
                    "reason": f"Score: {best_match['score']:.1f}"
                }
            else:
                # Fallback
                plan["meals"][m_type] = {
                    "dish": "No suitable recipe found",
                    "type": "FALLBACK",
                    "calories": 0,
                    "macros": {"p": 0, "c": 0, "f": 0},
                    "source": "N/A",
                    "match_percent": 0,
                    "missing": [],
                    "reason": "No match"
                }
                
        return plan

    def _estimate_calories(self, recipe: Dict) -> int:
        # If recipe has macros, calc from there
        if "macros" in recipe:
            m = recipe["macros"]
            return (m["p"] * 4) + (m["c"] * 4) + (m["f"] * 9)
        return 500 # Default fallback

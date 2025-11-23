import json
import os
from typing import List, Dict, Tuple

class Chef:
    def __init__(self, recipes_path: str):
        self.recipes_path = recipes_path
        self.recipes = self._load_recipes()

    def _load_recipes(self) -> List[Dict]:
        if not os.path.exists(self.recipes_path):
            return []
        try:
            with open(self.recipes_path, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []

    def match_recipes(self, inventory: List[Dict], context_tags: List[str], meal_type: str = None) -> List[Dict]:
        """
        Finds recipes that match the context and inventory.
        Returns a list of recipes with a 'match_score' and 'missing_ingredients'.
        """
        matches = []
        inventory_names = {item["name"] for item in inventory}

        for recipe in self.recipes:
            score = 0
            
            # Filter by Meal Type (optional)
            if meal_type and recipe.get("type") != meal_type and recipe.get("type") != "ALL":
                continue # Skip if strict meal type mismatch, but for now let's be flexible or just score lower?
                # Let's enforce strict type for simplicity if provided.
                pass

            # Context Match
            if recipe.get("weather_tag") in context_tags or recipe.get("weather_tag") == "ALL":
                score += 2
            
            # Inventory Match
            missing = []
            found_count = 0
            total_ingredients = len(recipe["ingredients"])
            
            for ing in recipe["ingredients"]:
                name = ing.get("item")
                # Simple name match for now
                if name in inventory_names:
                    found_count += 1
                else:
                    missing.append(name)
            
            match_percent = found_count / total_ingredients if total_ingredients > 0 else 0
            score += (match_percent * 5) # Up to 5 points for inventory match

            matches.append({
                "recipe": recipe,
                "score": score,
                "match_percent": int(match_percent * 100),
                "missing": missing
            })
        
        # Sort by score desc
        matches.sort(key=lambda x: x["score"], reverse=True)
        return matches

    def get_recipe_by_name(self, name: str) -> Dict:
        for recipe in self.recipes:
            if recipe["name"] == name:
                return recipe
        return None

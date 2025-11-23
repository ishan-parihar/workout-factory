from typing import List, Dict

def get_context_score(weather: str, activity: str, food_item: Dict) -> int:
    """
    Calculates a suitability score for a food item based on weather and activity context.
    Higher score means better match.
    """
    score = 0
    tags = food_item.get("tags", [])
    season = food_item.get("season", [])

    # Weather Logic
    if weather == "COLD":
        if "ROOT_VEG" in tags or "STEW" in tags or "DENSE_PROTEIN" in tags or "LEGUME" in tags:
            score += 2
        if "WINTER" in season or "ALL" in season:
            score += 1
    elif weather == "HOT":
        if "HYDRATION" in tags or "FRUIT" in tags or "SALAD" in tags or "LIGHT" in tags:
            score += 2
        if "SUMMER" in season or "ALL" in season:
            score += 1
    elif weather == "HUMID":
        if "HYDRATION" in tags:
            score += 2

    # Activity Logic
    if activity == "POST_HIIT":
        if "HIGH_GI" in tags or "LEAN_PROTEIN" in tags:
            score += 3
    elif activity == "ACTIVE":
        if "COMPLEX_CARB" in tags or "PROTEIN" in tags:
            score += 2
    elif activity == "SEDENTARY":
        if "LOW_CAL" in tags or "HIGH_FIBER" in tags:
            score += 2
    elif activity == "REST_DAY":
        if "PROTEIN" in tags or "HEALTHY_FAT" in tags:
            score += 2

    return score

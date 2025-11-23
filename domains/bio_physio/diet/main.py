import os
import sys
import time
import questionary
from rich.prompt import Prompt, Confirm

# Add the current directory to sys.path to allow imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.inventory_mgr import InventoryManager
from modules.engine import DietEngine
from modules.shopping import ShoppingManager
from ui.kitchen_tui import KitchenTUI

# Constants
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
FOOD_DB_PATH = os.path.join(DATA_DIR, "food_db.json")
RECIPES_PATH = os.path.join(DATA_DIR, "recipes.json")
INVENTORY_PATH = os.path.join(DATA_DIR, "inventory.json")
HISTORY_PATH = os.path.join(DATA_DIR, "history.json")
SHOPPING_PATH = os.path.join(DATA_DIR, "shopping_list.json")

def main():
    tui = KitchenTUI()
    
    # Initialize Modules
    inventory_mgr = InventoryManager(INVENTORY_PATH)
    shopping_mgr = ShoppingManager(SHOPPING_PATH)
    engine = DietEngine(FOOD_DB_PATH, RECIPES_PATH, inventory_mgr)

    # Initial State
    weather = "COLD" # Simulated
    activity_level = "SEDENTARY"
    consumed = {"calories": 0, "protein": 0, "carbs": 0, "fats": 0}
    
    # Main Loop
    while True:
        # 1. Generate Plan (Dynamic based on current state)
        daily_plan = engine.generate_daily_plan(weather, activity_level, goal="MAINTENANCE")
        targets = daily_plan["targets"]
        
        # 2. Render HUD
        context_str = f"Weather: {weather} | Activity: {activity_level}"
        rec_str = "Focus on High Protein" if "POST" in activity_level else "Balanced Maintenance"
        inventory_summary = inventory_mgr.get_all_items()
        
        tui.render_hud(context_str, targets, consumed, inventory_summary, rec_str)
        
        # 3. Menu
        action = questionary.select(
            "What would you like to do?",
            choices=[
                "🍳 Cook & Log Meal",
                "📦 Manage Inventory",
                "🛒 View Shopping List",
                "📊 Bio-Settings (Activity/Weather)",
                "❌ Exit"
            ]
        ).ask()
        
        if action == "❌ Exit":
            break
            
        elif action == "📊 Bio-Settings (Activity/Weather)":
            activity_level = questionary.select(
                "Select Activity Level:",
                choices=["SEDENTARY", "ACTIVE", "POST_HIIT", "REST_DAY"]
            ).ask()
            # Weather could be added here too
            
        elif action == "📦 Manage Inventory":
            inv_action = questionary.select(
                "Inventory Action:",
                choices=["Add Item", "Remove Item", "Back"]
            ).ask()
            
            if inv_action == "Add Item":
                # Smart Add
                # Get categories/items from food_db
                food_db = engine.food_db
                food_names = [f["name"] for f in food_db]
                
                item_name = questionary.autocomplete(
                    "Start typing item name:",
                    choices=food_names
                ).ask()
                
                if item_name:
                    qty = questionary.text("Quantity (e.g., 1, 100g):").ask()
                    # Simple parsing for now, assuming int for count or just storing string?
                    # InventoryMgr expects int for quantity currently.
                    # Let's try to parse int, else default 1
                    try:
                        qty_int = int(''.join(filter(str.isdigit, qty)))
                    except ValueError:
                        qty_int = 1
                        
                    inventory_mgr.add_item(item_name, qty_int, "2025-12-31")
                    tui.console.print(f"[green]Added {qty_int} of {item_name}[/green]")
                    time.sleep(1)

        elif action == "🛒 View Shopping List":
            s_list = shopping_mgr.get_list()
            tui.console.clear()
            tui.console.print("[bold underline]Shopping List[/bold underline]")
            if not s_list:
                tui.console.print("[dim]List is empty.[/dim]")
            for item in s_list:
                tui.console.print(f"- {item['name']} ({item['quantity']})")
            questionary.press_any_key_to_continue().ask()

        elif action == "🍳 Cook & Log Meal":
            tui.display_meal_plan(daily_plan)
            meal_choice = questionary.select(
                "Select Meal to Cook:",
                choices=["BREAKFAST", "LUNCH", "DINNER", "Back"]
            ).ask()
            
            if meal_choice != "Back":
                meal = daily_plan["meals"][meal_choice]
                if meal["type"] == "RECIPE":
                    # Check missing
                    if meal["missing"]:
                        tui.console.print(f"[red]Missing Ingredients: {', '.join(meal['missing'])}[/red]")
                        if questionary.confirm("Add missing items to Shopping List?").ask():
                            for missing in meal["missing"]:
                                shopping_mgr.add_item(missing, "1 pack") # Default qty
                            tui.console.print("[green]Items added to Shopping List![/green]")
                            time.sleep(1)
                        
                        if not questionary.confirm("Cook anyway (Simulate)?").ask():
                            continue

                    recipe = engine.chef.get_recipe_by_name(meal["dish"])
                    if recipe:
                        tui.start_cooking_mode(recipe)
                        # Log it
                        # Update consumed (simulated)
                        consumed["calories"] += meal["calories"]
                        consumed["protein"] += meal["macros"].get("p", 0)
                        consumed["carbs"] += meal["macros"].get("c", 0)
                        consumed["fats"] += meal["macros"].get("f", 0)
                        tui.console.print("[green]Meal Logged![/green]")
                        time.sleep(1)
                else:
                    tui.console.print("[yellow]Not a recipe.[/yellow]")
                    time.sleep(1)

if __name__ == "__main__":
    main()

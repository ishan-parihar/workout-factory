import json
import os
from typing import List, Dict, Optional

class InventoryManager:
    def __init__(self, inventory_file: str):
        self.inventory_file = inventory_file
        self.inventory = self.load_inventory()

    def load_inventory(self) -> List[Dict]:
        if not os.path.exists(self.inventory_file):
            return []
        try:
            with open(self.inventory_file, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []

    def save_inventory(self):
        with open(self.inventory_file, 'w') as f:
            json.dump(self.inventory, f, indent=2)

    def add_item(self, name: str, quantity: int, expiration_est: str):
        # Check if item exists, update quantity if so
        for item in self.inventory:
            if item["name"] == name:
                item["quantity"] += quantity
                # Keep the earliest expiration if merging? Or latest? 
                # For simplicity, let's just update if the new one is sooner or keep old.
                # Actually, let's just overwrite for now or append as separate entry?
                # Simplest: Update quantity, ignore expiration update for existing batch logic for now.
                self.save_inventory()
                return
        
        # New item
        self.inventory.append({
            "name": name,
            "quantity": quantity,
            "expiration_est": expiration_est
        })
        self.save_inventory()

    def remove_item(self, name: str, quantity: int) -> bool:
        for item in self.inventory:
            if item["name"] == name:
                if item["quantity"] >= quantity:
                    item["quantity"] -= quantity
                    if item["quantity"] <= 0:
                        self.inventory.remove(item)
                    self.save_inventory()
                    return True
                else:
                    return False # Not enough quantity
        return False # Item not found

    def check_availability(self, ingredient_name: str) -> int:
        for item in self.inventory:
            if item["name"] == ingredient_name:
                return item["quantity"]
        return 0

    def get_all_items(self) -> List[Dict]:
        return self.inventory

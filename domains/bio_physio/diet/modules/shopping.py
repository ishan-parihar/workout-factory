import json
import os
from typing import List, Dict

class ShoppingManager:
    def __init__(self, shopping_list_path: str):
        self.shopping_list_path = shopping_list_path
        self.shopping_list = self.load_list()

    def load_list(self) -> List[Dict]:
        if not os.path.exists(self.shopping_list_path):
            return []
        try:
            with open(self.shopping_list_path, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []

    def save_list(self):
        with open(self.shopping_list_path, 'w') as f:
            json.dump(self.shopping_list, f, indent=2)

    def add_item(self, name: str, quantity: str):
        # Check if item exists, update quantity (append string for now as units vary)
        for item in self.shopping_list:
            if item["name"] == name:
                # Simple concatenation for now to avoid unit parsing complexity in this phase
                if quantity not in item["quantity"]:
                     item["quantity"] += f" + {quantity}"
                self.save_list()
                return

        self.shopping_list.append({
            "name": name,
            "quantity": quantity,
            "checked": False
        })
        self.save_list()

    def clear_list(self):
        self.shopping_list = []
        self.save_list()

    def get_list(self) -> List[Dict]:
        return self.shopping_list

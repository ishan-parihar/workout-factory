import json
import os
from workout_factory.core.config import HISTORY_FILE, DATA_DIR

class Database:
    def __init__(self):
        self.history_file = HISTORY_FILE
        self.ensure_persistence()

    def ensure_persistence(self):
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)
        if not os.path.exists(self.history_file):
            with open(self.history_file, 'w') as f:
                json.dump([], f)

    def get_history(self):
        try:
            with open(self.history_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def save_workout(self, log_entry):
        history = self.get_history()
        history.append(log_entry)
        with open(self.history_file, 'w') as f:
            json.dump(history[-30:], f) # Keep last 30

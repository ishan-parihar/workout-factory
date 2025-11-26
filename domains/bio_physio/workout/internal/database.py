import json
import os
import logging
from datetime import datetime
from core.config import Config
from gateways.notion_gateway import NotionGateway

# Local fallback paths
DATA_DIR = "data"
HISTORY_FILE = os.path.join(DATA_DIR, "workout_history.json")

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.history_file = HISTORY_FILE
        self.notion = NotionGateway()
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
        # 1. Save Local
        history = self.get_history()
        history.append(log_entry)
        with open(self.history_file, 'w') as f:
            json.dump(history[-30:], f) # Keep last 30
            
        # 2. Sync to Notion
        self._sync_to_notion(log_entry)

    def get_last_incomplete_workout(self):
        """
        Get the most recent incomplete workout from history.
        Returns None if no incomplete workouts exist.
        """
        history = self.get_history()
        for entry in reversed(history):
            if entry.get('status') == 'Incomplete':
                return entry
        return None
    
    def update_workout_status(self, workout_date, new_status, rpe=None):
        """
        Update the status of a specific workout in history.
        Matches workout by date field.
        """
        history = self.get_history()
        updated = False
        
        for entry in history:
            if entry.get('date') == workout_date:
                entry['status'] = new_status
                if rpe is not None:
                    entry['rpe'] = rpe
                updated = True
                break
        
        if updated:
            with open(self.history_file, 'w') as f:
                json.dump(history[-30:], f)
        
        return updated

    def _sync_to_notion(self, entry):
        if not Config.NOTION_JOURNAL_DB_ID: # Using Journal DB for now as generic log
             logger.warning("Notion DB ID not set for workouts.")
             return

        try:
            # Construct Notion Properties
            props = {
                "Name": NotionGateway.title(f"Workout: {entry.get('focus', 'General')}"),
                "Date": NotionGateway.date(entry.get('date', datetime.now().isoformat())),
                "Content": NotionGateway.rich_text(f"Intensity: {entry.get('intensity')}\nRPE: {entry.get('rpe')}\nExercises: {', '.join(entry.get('exercises_performed', []))}")
            }
            
            self.notion.create_entry(Config.NOTION_JOURNAL_DB_ID, props)
            logger.info("Workout synced to Notion.")
        except Exception as e:
            logger.error(f"Failed to sync workout to Notion: {e}")

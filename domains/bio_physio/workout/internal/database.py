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

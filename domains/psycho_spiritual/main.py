import logging
from datetime import datetime, timedelta
from core.nexus import Nexus
from gateways.notion_gateway import NotionGateway
from core.config import Config
from domains.psycho_spiritual.engine import EmotionalAnalyzer, ProtocolDispatcher

logger = logging.getLogger(__name__)

class PsychoSpiritualDomain:
    """
    Domain: Psycho-Spiritual
    Responsibility: Therapy, Shadow Work, Meditation, Journaling.
    """
    
    def __init__(self):
        self.notion = NotionGateway()
        Nexus.subscribe("user_message", self._process_journal_entry)
        Nexus.subscribe("morning_journal_check", self._check_journal_consistency)

    def _process_journal_entry(self, payload):
        """
        Analyze user message. If it's a journal entry, log it.
        """
        user_id = payload.get("user_id")
        text = payload.get("text")
        
        # 1. Analyze Emotion
        state = EmotionalAnalyzer.analyze(text)
        
        # 2. Log to Notion
        if state == "SHADOW_TRIGGER":
            self._log_shadow_work(text)
            Nexus.publish("notify_user", "Logged to Shadow Work DB.")
        else:
            self._log_journal(text, state)
            Nexus.publish("notify_user", f"Logged to Journal (State: {state}).")
            
        # 3. Dispatch Protocol if needed
        if state != "NEUTRAL":
            ProtocolDispatcher.dispatch(state, user_id)

    def _log_shadow_work(self, text: str):
        if not Config.NOTION_SHADOW_WORK_DB_ID:
            logger.warning("Shadow Work DB ID not set.")
            return

        self.notion.create_entry(Config.NOTION_SHADOW_WORK_DB_ID, {
            "Name": NotionGateway.title(f"Entry {datetime.now().isoformat()}"),
            "Content": NotionGateway.rich_text(text),
            "Date": NotionGateway.date(datetime.now().isoformat())
        })

    def _log_journal(self, text: str, state: str = "NEUTRAL"):
        if not Config.NOTION_JOURNAL_DB_ID:
            logger.warning("Journal DB ID not set.")
            return

        self.notion.create_entry(Config.NOTION_JOURNAL_DB_ID, {
            "Name": NotionGateway.title(f"Journal {datetime.now().isoformat()}"),
            "Content": NotionGateway.rich_text(text),
            "Date": NotionGateway.date(datetime.now().isoformat()),
            "Tags": {"select": {"name": state}} # Assuming Tags property exists
        })

    def _check_journal_consistency(self, payload=None):
        """
        Check if user has journaled today.
        If not, Nexus/Scheduler has already triggered the nudge, 
        but this domain could add extra logic (e.g. check streak).
        """
        # Logic to check Notion for today's entry could go here.
        pass

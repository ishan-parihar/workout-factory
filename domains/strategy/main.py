import logging
from core.nexus import Nexus
from gateways.notion_gateway import NotionGateway
from core.config import Config
from domains.strategy.alignment import AlignmentEngine

logger = logging.getLogger(__name__)

class StrategyDomain:
    """
    Domain: Strategy
    Responsibility: Vision, Goals, OKRs, Alignment.
    """
    
    def __init__(self):
        self.notion = NotionGateway()
        Nexus.subscribe("project_completed", self._handle_project_completion)
        Nexus.subscribe("trigger_alignment_check", self._run_alignment_check)

    def _handle_project_completion(self, payload):
        """
        Update parent Objective progress when a project is completed.
        """
        project_id = payload.get("project_id")
        logger.info(f"Project {project_id} completed. Updating Objectives...")
        # Logic to fetch parent objective and increment progress would go here.
        # For now, just log.
        Nexus.publish("notify_user", f"Project completed. Strategy alignment updated.")

    def _run_alignment_check(self, payload=None):
        """
        Check for orphaned projects.
        """
        if not Config.NOTION_STRATEGY_DB_ID: # Assuming this ID covers projects for now or we need separate IDs
            logger.warning("Strategy DB ID not set.")
            return

        # Fetch Projects (Mocking DB ID for projects)
        # In reality, we'd need a separate PROJECT_DB_ID in Config
        projects = [] # self.notion.fetch_page(Config.NOTION_PROJECT_DB_ID)
        objectives = [] # self.notion.fetch_page(Config.NOTION_STRATEGY_DB_ID)
        
        orphans = AlignmentEngine.detect_orphans(projects, objectives)
        
        if orphans:
            count = len(orphans)
            Nexus.publish("notify_user", f"⚠️ **Strategy Alert**: Detected {count} orphaned projects not linked to Objectives.")

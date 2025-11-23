import logging
from core.nexus import Nexus
from gateways.notion_gateway import NotionGateway
from core.config import Config
from domains.temporal.analytics import FlowStateEngine

logger = logging.getLogger(__name__)

class TemporalDomain:
    """
    Domain: Temporal
    Responsibility: Time Tracking, Flow State, Chronotype.
    """
    
    def __init__(self):
        self.notion = NotionGateway()
        Nexus.subscribe("weekly_insight_report", self._generate_weekly_report)

    def _generate_weekly_report(self, payload=None):
        """
        Generate weekly flow state insight.
        """
        if not Config.NOTION_TASK_DB_ID: # Using Task DB as Activity Log for now
            logger.warning("Activity Log DB ID not set.")
            return

        # Fetch Activity Logs (Mocking)
        logs = [] # self.notion.fetch_page(Config.NOTION_ACTIVITY_LOG_DB_ID)
        
        chronotype = FlowStateEngine.analyze_chronotype(logs)
        
        # Mock Intent vs Reality
        report = FlowStateEngine.analyze_intent_vs_reality(40.0, logs) # Assume 40h planned
        
        msg = f"⏳ **Weekly Temporal Insight**\n"
        msg += f"- **Chronotype**: {chronotype}\n"
        msg += f"- **Efficiency**: {report['efficiency']}% ({report['actual']}h logged / {report['planned']}h planned)\n"
        
        if report['efficiency'] < 70:
             msg += "⚠️ **Insight**: You are overestimating your capacity. Adjusting next week's plan recommended."
             
        Nexus.publish("notify_user", msg)

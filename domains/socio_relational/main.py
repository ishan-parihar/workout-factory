import logging
from core.nexus import Nexus
from gateways.notion_gateway import NotionGateway
from core.config import Config
from domains.socio_relational.engine import SocialGravityEngine

logger = logging.getLogger(__name__)

class SocioRelationalDomain:
    """
    Domain: Socio-Relational
    Responsibility: CRM, Relationships, Social Gravity.
    """
    
    def __init__(self):
        self.notion = NotionGateway()
        Nexus.subscribe("daily_social_check", self._run_daily_check)
        Nexus.subscribe("meeting_scheduled", self._handle_meeting_context)

    def _run_daily_check(self, payload=None):
        """
        Check for relationship decay.
        """
        if not Config.NOTION_CRM_DB_ID: # Needs separate ID
            logger.warning("CRM DB ID not set.")
            return

        # Fetch People (Mocking DB fetch)
        people = [] # self.notion.fetch_page(Config.NOTION_CRM_DB_ID)
        reconnect_list = SocialGravityEngine.get_reconnection_list(people)
        
        if reconnect_list:
            msg = "❤️ **Social Gravity Alert**: The following connections are decaying:\n"
            for p in reconnect_list[:5]: # Limit to 5
                msg += f"- {p['name']} ({p['tier']})\n"
            Nexus.publish("notify_user", msg)

    def _handle_meeting_context(self, payload):
        """
        Provide context for upcoming meetings.
        """
        person_name = payload.get("person_name")
        # Logic to fetch last journal entry about this person
        # For now, mock it
        Nexus.publish("notify_user", f"🤝 **Meeting Context**: Meeting with {person_name}. Last time you spoke, they were excited about their new project.")

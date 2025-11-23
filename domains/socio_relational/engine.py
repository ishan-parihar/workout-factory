import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class SocialGravityEngine:
    """
    Manages relationship decay and reconnection prompts.
    """
    
    DECAY_THRESHOLDS = {
        "Tier 1": 7,   # Inner Circle: 1 week
        "Tier 2": 30,  # Friends: 1 month
        "Tier 3": 90   # Network: 3 months
    }

    @classmethod
    def calculate_decay(cls, last_contact_str: str, tier: str) -> bool:
        """
        Determines if a contact has decayed based on tier.
        """
        if not last_contact_str:
            return True # Never contacted? Decay.
            
        try:
            last_contact = datetime.fromisoformat(last_contact_str).date()
            today = datetime.now().date()
            days_since = (today - last_contact).days
            
            threshold = cls.DECAY_THRESHOLDS.get(tier, 90)
            return days_since > threshold
            
        except ValueError:
            return False

    @classmethod
    def get_reconnection_list(cls, people: list) -> list:
        """
        Returns list of people who need reconnection.
        """
        reconnect_list = []
        
        for person in people:
            # Schema: Name (title), Tier (select), Last Contact (date)
            name = "Unknown"
            if "Name" in person["properties"]:
                title_list = person["properties"]["Name"].get("title", [])
                if title_list:
                    name = title_list[0].get("text", {}).get("content", "Unknown")
            
            tier = "Tier 3"
            if "Connection Tier" in person["properties"]:
                select = person["properties"]["Connection Tier"].get("select")
                if select:
                    tier = select.get("name", "Tier 3")
            
            last_contact = None
            if "Last Contact" in person["properties"]:
                date_prop = person["properties"]["Last Contact"].get("date")
                if date_prop:
                    last_contact = date_prop.get("start")
            
            if cls.calculate_decay(last_contact, tier):
                reconnect_list.append({"name": name, "tier": tier, "last_contact": last_contact})
                
        return reconnect_list

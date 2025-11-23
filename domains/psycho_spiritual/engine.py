import logging
from core.nexus import Nexus
from domains.psycho_spiritual.protocols import PROTOCOLS

logger = logging.getLogger(__name__)

class EmotionalAnalyzer:
    """
    Analyzes text for emotional state.
    Simple keyword matching for now.
    """
    
    KEYWORDS = {
        "anxious": "HIGH_ANXIETY",
        "anxiety": "HIGH_ANXIETY",
        "fear": "HIGH_ANXIETY",
        "panic": "HIGH_ANXIETY",
        "tired": "BURNOUT",
        "exhausted": "BURNOUT",
        "burnout": "BURNOUT",
        "sad": "LOW_MOTIVATION",
        "depressed": "LOW_MOTIVATION",
        "unmotivated": "LOW_MOTIVATION",
        "lazy": "LOW_MOTIVATION",
        "angry": "SHADOW_TRIGGER",
        "resentful": "SHADOW_TRIGGER",
        "jealous": "SHADOW_TRIGGER"
    }

    @classmethod
    def analyze(cls, text: str) -> str:
        text = text.lower()
        for word, state in cls.KEYWORDS.items():
            if word in text:
                return state
        return "NEUTRAL"

class ProtocolDispatcher:
    """
    Selects and dispatches therapeutic protocols.
    """
    
    @staticmethod
    def get_protocol(state: str) -> dict:
        return PROTOCOLS.get(state, PROTOCOLS["DEFAULT"])

    @staticmethod
    def dispatch(state: str, user_id: int = None):
        protocol = ProtocolDispatcher.get_protocol(state)
        message = f"🛡️ **Protocol Activated: {protocol['name']}**\n\n{protocol['description']}"
        
        # Publish notification
        Nexus.publish("notify_user", message)
        
        # Publish State Update for Burnout Shield
        Nexus.publish("user_state_update", {"state": state})

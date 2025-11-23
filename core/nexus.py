import logging
from typing import Callable, Dict, List, Any

logger = logging.getLogger(__name__)

class Nexus:
    """
    The Central Nervous System of Titan LifeOS.
    Handles event dispatching between domains and gateways.
    """
    _subscribers: Dict[str, List[Callable]] = {}

    @classmethod
    def subscribe(cls, event_type: str, handler: Callable):
        """Register a handler for a specific event type."""
        if event_type not in cls._subscribers:
            cls._subscribers[event_type] = []
        cls._subscribers[event_type].append(handler)
        logger.debug(f"Subscribed {handler.__name__} to {event_type}")

    @classmethod
    def publish(cls, event_type: str, payload: Any = None):
        """Broadcast an event to all subscribers."""
        logger.info(f"Event Published: {event_type}")
        if event_type in cls._subscribers:
            for handler in cls._subscribers[event_type]:
                try:
                    handler(payload)
                except Exception as e:
                    logger.error(f"Error in handler {handler.__name__} for event {event_type}: {e}")

    # Future hook for AI Agent Router
    @classmethod
    def agent_router(cls, query: str):
        """
        Placeholder for LLM-based routing.
        Will decide which domain should handle a complex user query.
        """
        pass

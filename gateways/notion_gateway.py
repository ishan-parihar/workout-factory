import requests
import time
import logging
from typing import Dict, Any, List, Optional
from core.config import Config

logger = logging.getLogger(__name__)

class NotionGateway:
    """
    Bridge between Titan LifeOS and Notion (The Second Brain).
    Handles API communication, rate limiting, and schema mapping.
    """
    BASE_URL = "https://api.notion.com/v1"
    
    def __init__(self):
        self.headers = {
            "Authorization": f"Bearer {Config.NOTION_TOKEN}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28"
        }

    def _request(self, method: str, endpoint: str, payload: Optional[Dict] = None, retries: int = 3) -> Optional[Dict]:
        """Internal method to handle requests with rate limiting and retries."""
        url = f"{self.BASE_URL}/{endpoint}"
        for attempt in range(retries):
            try:
                response = requests.request(method, url, headers=self.headers, json=payload)
                
                if response.status_code == 429:
                    retry_after = int(response.headers.get("Retry-After", 5))
                    logger.warning(f"Rate limited. Waiting {retry_after}s...")
                    time.sleep(retry_after)
                    continue
                
                response.raise_for_status()
                return response.json()
                
            except requests.exceptions.RequestException as e:
                logger.error(f"Request failed ({method} {url}): {e}")
                if attempt == retries - 1:
                    logger.error("Max retries reached.")
                    return None
                time.sleep(1 * (attempt + 1)) # Exponential backoff
        return None

    def fetch_page(self, database_id: str, filter_criteria: Optional[Dict] = None) -> List[Dict]:
        """
        Query a database.
        :param database_id: The ID of the Notion Database.
        :param filter_criteria: Notion API filter object.
        :return: List of page objects.
        """
        payload = {"database_id": database_id}
        if filter_criteria:
            payload["filter"] = filter_criteria
            
        data = self._request("POST", f"databases/{database_id}/query", payload)
        return data.get("results", []) if data else []

    def create_entry(self, database_id: str, properties: Dict[str, Any]) -> Optional[Dict]:
        """
        Create a new page in a database.
        :param database_id: Target Database ID.
        :param properties: Dictionary of page properties matching the schema.
        :return: The created page object.
        """
        payload = {
            "parent": {"database_id": database_id},
            "properties": properties
        }
        return self._request("POST", "pages", payload)

    def update_property(self, page_id: str, properties: Dict[str, Any]) -> Optional[Dict]:
        """
        Update properties of an existing page.
        :param page_id: The ID of the page to update.
        :param properties: Dictionary of properties to update.
        :return: The updated page object.
        """
        payload = {"properties": properties}
        return self._request("PATCH", f"pages/{page_id}", payload)

    # --- Helper Methods for Common Schema Types ---
    
    @staticmethod
    def title(content: str) -> Dict:
        return {"title": [{"text": {"content": content}}]}

    @staticmethod
    def rich_text(content: str) -> Dict:
        return {"rich_text": [{"text": {"content": content}}]}

    @staticmethod
    def number(value: float) -> Dict:
        return {"number": value}

    @staticmethod
    def select(name: str) -> Dict:
        return {"select": {"name": name}}

    @staticmethod
    def date(start: str, end: Optional[str] = None) -> Dict:
        d = {"start": start}
        if end: d["end"] = end
        return {"date": d}

from core.nexus import Nexus
from gateways.notion_gateway import NotionGateway
from core.config import Config
from domains.executive.engine import TaskScorer, CapacityManager

logger = logging.getLogger(__name__)

class ExecutiveDomain:
    """
    Domain: Executive
    Responsibility: Tasks, Sprint Management, Project Management.
    """
    
    def __init__(self):
        self.notion = NotionGateway()
        self.burnout_mode = False
        Nexus.subscribe("morning_briefing", self._generate_morning_briefing)
        Nexus.subscribe("user_state_update", self._handle_state_update)
        Nexus.subscribe("user_message", self._handle_new_task)

    def _handle_state_update(self, payload):
        state = payload.get("state", "NEUTRAL")
        if state in ["BURNOUT", "HIGH_STRESS"]:
            self.burnout_mode = True
            logger.warning("Burnout Shield Activated.")
        else:
            self.burnout_mode = False

    def _handle_new_task(self, payload):
        if payload.get("type") != "task":
            return

        if self.burnout_mode:
            Nexus.publish("notify_user", "🛡️ **Safety Protocol Active**: You are in a High Stress state. New tasks are blocked until you complete a Decompression Protocol.")
            return

        text = payload.get("text")
        # Logic to add task to Notion would go here
        # For now, just acknowledge
        Nexus.publish("notify_user", f"Task '{text}' added to Inbox.")


    def _generate_morning_briefing(self, payload=None):
        """
        Fetch top priorities and send them via Telegram.
        """
        if not Config.NOTION_TASK_DB_ID:
            logger.warning("Task DB ID not set.")
            return

        # Filter for Not Done tasks
        filter_criteria = {
            "property": "Status",
            "status": {
                "does_not_equal": "Done"
            }
        }
        
        tasks = self.notion.fetch_page(Config.NOTION_TASK_DB_ID, filter_criteria)
        
        # Sort by Urgency Score
        # We need to fetch properties to calculate score
        scored_tasks = []
        for task in tasks:
            score = TaskScorer.calculate_score(task)
            scored_tasks.append((score, task))
            
        # Sort descending by score
        scored_tasks.sort(key=lambda x: x[0], reverse=True)
        
        top_tasks = [t[1] for t in scored_tasks[:3]]
        
        # Check Capacity
        capacity_report = CapacityManager.check_capacity(tasks)
        
        message = f"🌅 **Morning Briefing**\n"
        message += f"Sprint Load: {capacity_report['total_points']}/{capacity_report['max_points']} ({capacity_report['utilization']}%)\n"
        
        if capacity_report['is_overloaded']:
             message += "⚠️ **WARNING: Sprint Overloaded!** Consider rescheduling.\n"
        
        message += "\n**Top 3 Priorities:**\n"
        for task in top_tasks:
            title = "Untitled"
            if "Name" in task["properties"]:
                title_list = task["properties"]["Name"].get("title", [])
                if title_list:
                    title = title_list[0].get("text", {}).get("content", "Untitled")
            
            # Add Score to display
            score = TaskScorer.calculate_score(task)
            message += f"- {title} (Urgency: {score})\n"
            
        Nexus.publish("notify_user", message)

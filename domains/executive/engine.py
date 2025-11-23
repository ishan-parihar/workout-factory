import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class TaskScorer:
    """
    Calculates the Urgency Score for tasks.
    Formula: Score = Priority_Weight / (Days_Until_Due + 0.1)
    """
    
    PRIORITY_WEIGHTS = {
        "High": 100,
        "Medium": 50,
        "Low": 10,
        "Urgent": 200
    }

    @classmethod
    def calculate_score(cls, task: dict) -> float:
        # Extract Priority
        priority = "Medium"
        if "Priority" in task.get("properties", {}):
            select = task["properties"]["Priority"].get("select")
            if select:
                priority = select.get("name", "Medium")
        
        weight = cls.PRIORITY_WEIGHTS.get(priority, 50)

        # Extract Due Date
        due_date_str = None
        if "Due Date" in task.get("properties", {}):
            date_prop = task["properties"]["Due Date"].get("date")
            if date_prop:
                due_date_str = date_prop.get("start")

        if not due_date_str:
            # No due date? Treat as far future (low urgency) or immediate depending on philosophy.
            # Let's treat as 7 days out.
            days_until_due = 7.0
        else:
            try:
                due_date = datetime.fromisoformat(due_date_str).date()
                today = datetime.now().date()
                days_until_due = (due_date - today).days
                
                # If overdue, days is negative. We want high score.
                # Formula check: 100 / (-1 + 0.1) = -111. 
                # We want overdue to be HIGHER than due today.
                # Let's clamp days_until_due to be at least 0 for the denominator, 
                # or handle overdue separately.
                
                if days_until_due < 0:
                    # Overdue! Multiplier.
                    return weight * 2.0 + abs(days_until_due) * 10
                
            except ValueError:
                days_until_due = 7.0

        # Avoid division by zero
        score = weight / (max(0, days_until_due) + 0.5)
        return round(score, 2)

class CapacityManager:
    """
    Manages Daily Sprint Capacity.
    """
    MAX_DAILY_POINTS = 100
    
    EFFORT_POINTS = {
        "Deep Work": 20,
        "Meeting": 10,
        "Admin": 5,
        "Quick": 2
    }

    @classmethod
    def check_capacity(cls, tasks: list) -> dict:
        """
        Calculates total points for the given list of tasks.
        Returns dict with total, max, and warning flag.
        """
        total_points = 0
        for task in tasks:
            # Extract Effort Tag
            effort = "Admin" # Default
            if "Effort" in task.get("properties", {}):
                select = task["properties"]["Effort"].get("select")
                if select:
                    effort = select.get("name", "Admin")
            
            points = cls.EFFORT_POINTS.get(effort, 5)
            total_points += points

        return {
            "total_points": total_points,
            "max_points": cls.MAX_DAILY_POINTS,
            "is_overloaded": total_points > cls.MAX_DAILY_POINTS,
            "utilization": round((total_points / cls.MAX_DAILY_POINTS) * 100, 1)
        }

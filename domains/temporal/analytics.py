import logging
from collections import defaultdict
from datetime import datetime

logger = logging.getLogger(__name__)

class FlowStateEngine:
    """
    Analyzes time usage to optimize flow and productivity.
    """

    @staticmethod
    def analyze_chronotype(logs: list) -> str:
        """
        Identifies peak productivity hours based on 'Deep Work' logs.
        """
        hour_counts = defaultdict(int)
        
        for log in logs:
            # Schema: Tags (multi-select), Start Time (date with time)
            is_deep_work = False
            if "Tags" in log["properties"]:
                tags = log["properties"]["Tags"].get("multi_select", [])
                for tag in tags:
                    if tag["name"] == "Deep Work":
                        is_deep_work = True
                        break
            
            if is_deep_work:
                start_str = None
                if "Start Time" in log["properties"]:
                    date_prop = log["properties"]["Start Time"].get("date")
                    if date_prop:
                        start_str = date_prop.get("start")
                
                if start_str:
                    try:
                        dt = datetime.fromisoformat(start_str)
                        hour_counts[dt.hour] += 1
                    except ValueError:
                        continue
        
        if not hour_counts:
            return "Unknown (Insufficient Data)"
            
        peak_hour = max(hour_counts, key=hour_counts.get)
        
        if 5 <= peak_hour < 12:
            return "Lark (Morning Peak)"
        elif 12 <= peak_hour < 17:
            return "Third Bird (Afternoon Peak)"
        else:
            return "Owl (Evening Peak)"

    @staticmethod
    def analyze_intent_vs_reality(planned_hours: float, actual_logs: list) -> dict:
        """
        Compares planned capacity vs actual logged hours.
        """
        actual_hours = 0.0
        for log in logs:
             # Calculate duration from Start/End
             # Simplified: Assume each log is 1 hour if no end time, or calc diff
             actual_hours += 1.0 # Placeholder logic
             
        efficiency = 0.0
        if planned_hours > 0:
            efficiency = (actual_hours / planned_hours) * 100
            
        return {
            "planned": planned_hours,
            "actual": actual_hours,
            "efficiency": round(efficiency, 1)
        }

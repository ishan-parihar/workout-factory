import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class RunwayEngine:
    """
    Calculates Financial Health metrics.
    """
    
    INFLATION_RATE = 0.03

    @staticmethod
    def calculate_burn_rate(transactions: list) -> float:
        """
        Calculates average monthly spend based on last 3 months.
        """
        if not transactions:
            return 0.0
            
        total_spend = 0.0
        # Filter for expenses in last 90 days
        cutoff = datetime.now() - timedelta(days=90)
        
        for t in transactions:
            # Assume schema: Amount (number), Type (select: Expense), Date (date)
            t_date_str = t.get("properties", {}).get("Date", {}).get("date", {}).get("start")
            t_type = "Expense"
            if "Type" in t.get("properties", {}):
                select = t["properties"]["Type"].get("select")
                if select:
                    t_type = select.get("name", "Expense")
            
            if t_type == "Expense" and t_date_str:
                try:
                    t_date = datetime.fromisoformat(t_date_str)
                    if t_date >= cutoff:
                        amount = t.get("properties", {}).get("Amount", {}).get("number", 0)
                        total_spend += amount
                except ValueError:
                    continue
                    
        return round(total_spend / 3.0, 2)

    @staticmethod
    def calculate_runway(liquid_assets: float, burn_rate: float) -> float:
        if burn_rate <= 0:
            return 999.9 # Infinite runway
        return round(liquid_assets / burn_rate, 1)

    @classmethod
    def project_future_cost(cls, current_cost: float, years: int) -> float:
        return round(current_cost * ((1 + cls.INFLATION_RATE) ** years), 2)

class SubscriptionSniper:
    """
    Detects upcoming subscription renewals.
    """

    @staticmethod
    def check_renewals(subscriptions: list) -> list:
        """
        Returns list of subscriptions renewing in exactly 3 days.
        """
        alerts = []
        target_date = (datetime.now() + timedelta(days=3)).date()
        
        for sub in subscriptions:
            # Schema: Renewal Date (date), Name (title), Cost (number)
            date_prop = sub.get("properties", {}).get("Renewal Date", {}).get("date", {})
            if not date_prop:
                continue
                
            renewal_str = date_prop.get("start")
            if renewal_str:
                try:
                    renewal_date = datetime.fromisoformat(renewal_str).date()
                    if renewal_date == target_date:
                        name = "Unknown"
                        if "Name" in sub["properties"]:
                            title_list = sub["properties"]["Name"].get("title", [])
                            if title_list:
                                name = title_list[0].get("text", {}).get("content", "Unknown")
                        
                        cost = sub.get("properties", {}).get("Cost", {}).get("number", 0)
                        alerts.append({"name": name, "cost": cost, "date": renewal_str})
                except ValueError:
                    continue
        
        return alerts

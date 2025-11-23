import logging
from core.nexus import Nexus
from gateways.notion_gateway import NotionGateway
from core.config import Config
from domains.financial.engine import RunwayEngine, SubscriptionSniper

logger = logging.getLogger(__name__)

class FinancialDomain:
    """
    Domain: Financial
    Responsibility: ALM, Expenses, Budgeting, Runway.
    """
    
    def __init__(self):
        self.notion = NotionGateway()
        Nexus.subscribe("daily_finance_check", self._run_daily_check)
        Nexus.subscribe("strategy_goal_created", self._handle_new_goal)

    def _run_daily_check(self, payload=None):
        """
        Check subscriptions and runway.
        """
        if not Config.NOTION_FINANCE_DB_ID: # Needs separate IDs for Trans/Subs
            logger.warning("Finance DB ID not set.")
            return

        # 1. Check Subscriptions (Mocking DB fetch)
        subs = [] # self.notion.fetch_page(Config.NOTION_SUBSCRIPTION_DB_ID)
        alerts = SubscriptionSniper.check_renewals(subs)
        
        for alert in alerts:
            Nexus.publish("notify_user", f"💸 **Subscription Alert**: {alert['name']} (${alert['cost']}) renews in 3 days. Keep or Cancel?")

        # 2. Check Runway (Mocking)
        # transactions = self.notion.fetch_page(Config.NOTION_TRANSACTION_DB_ID)
        # burn_rate = RunwayEngine.calculate_burn_rate(transactions)
        # assets = 10000 # Fetch from Accounts DB
        # runway = RunwayEngine.calculate_runway(assets, burn_rate)
        
        # if runway < 6:
        #     Nexus.publish("notify_user", f"⚠️ **Financial Alert**: Runway is low ({runway} months). Burn Rate: ${burn_rate}/mo.")

    def _handle_new_goal(self, payload):
        """
        Calculate savings needed for a new strategy goal.
        """
        goal_name = payload.get("name")
        cost = payload.get("cost", 0)
        years = payload.get("years", 1)
        
        if cost > 0:
            future_cost = RunwayEngine.project_future_cost(cost, years)
            monthly_savings = future_cost / (years * 12)
            Nexus.publish("notify_user", f"💰 **Financial Plan**: To afford '{goal_name}' (${future_cost} w/ inflation) in {years} years, save **${monthly_savings:.0f}/mo**.")

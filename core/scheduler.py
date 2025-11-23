import time
import schedule
import logging
from datetime import datetime
from core.nexus import Nexus

logger = logging.getLogger(__name__)

class Scheduler:
    """
    The Heartbeat of Titan LifeOS.
    Manages periodic tasks and cron jobs.
    """
    
    def __init__(self):
        self.running = False

    def start(self):
        logger.info("Scheduler started.")
        self.running = True
        
        # Define standard schedules
        schedule.every().day.at("08:00").do(self._morning_briefing)
        schedule.every().day.at("09:00").do(self._morning_journal_check)
        schedule.every().day.at("10:00").do(self._daily_finance_check)
        schedule.every().day.at("11:00").do(self._daily_social_check)
        schedule.every().sunday.at("20:00").do(self._weekly_insight_report)
        schedule.every(60).seconds.do(self._heartbeat)

        while self.running:
            schedule.run_pending()
            time.sleep(1)

    def stop(self):
        self.running = False
        logger.info("Scheduler stopped.")

    def _heartbeat(self):
        """System pulse check."""
        # logger.debug("Heartbeat...")
        pass

    def _morning_briefing(self):
        """Trigger Morning Briefing Event."""
        Nexus.publish("morning_briefing")

    def _morning_journal_check(self):
        """Trigger Morning Journal Check Event."""
        Nexus.publish("morning_journal_check")

    def _daily_finance_check(self):
        """Trigger Daily Finance Check Event."""
        Nexus.publish("daily_finance_check")

    def _daily_social_check(self):
        """Trigger Daily Social Check Event."""
        Nexus.publish("daily_social_check")

    def _weekly_insight_report(self):
        """Trigger Weekly Insight Report Event."""
        Nexus.publish("weekly_insight_report")

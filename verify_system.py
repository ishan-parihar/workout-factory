import logging
import sys
import time
from datetime import datetime, timedelta
from core.config import Config
from gateways.notion_gateway import NotionGateway
from gateways.telegram_bot import TelegramBot
from core.nexus import Nexus

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Verification")

def test_notion():
    logger.info("--- Testing Notion Gateway ---")
    if not Config.NOTION_TOKEN:
        logger.error("NOTION_TOKEN not set. Skipping.")
        return

    gateway = NotionGateway()
    
    # Try to fetch a database (e.g., Journal DB)
    db_id = Config.NOTION_JOURNAL_DB_ID
    if not db_id:
        logger.warning("NOTION_JOURNAL_DB_ID not set. Cannot test fetch.")
    else:
        try:
            results = gateway.fetch_page(db_id)
            logger.info(f"Successfully fetched {len(results)} items from Journal DB.")
        except Exception as e:
            logger.error(f"Notion Fetch Failed: {e}")

def test_telegram():
    logger.info("--- Testing Telegram Bot ---")
    if not Config.TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN not set. Skipping.")
        return
        
    if not Config.TELEGRAM_CHAT_ID:
        logger.warning("TELEGRAM_CHAT_ID not set. Cannot test send_message.")
        return

    # Initialize Bot (starts polling in thread)
    bot = TelegramBot()
    time.sleep(2) # Give it time to start
    
    try:
        # We can't easily test sending without async loop in this script structure 
        # unless we use the internal method or run async.
        # But TelegramBot class has a _send_sync helper which uses asyncio.run
        bot._send_sync("Titan LifeOS Verification: Systems Online.")
        logger.info("Test message sent.")
    except Exception as e:
        logger.error(f"Telegram Send Failed: {e}")

from domains.executive.engine import TaskScorer, CapacityManager
from domains.psycho_spiritual.engine import EmotionalAnalyzer

def test_logic():
    logger.info("--- Testing Domain Logic ---")
    
    # 1. Test Task Scorer
    task = {
        "properties": {
            "Priority": {"select": {"name": "High"}},
            "Due Date": {"date": {"start": (datetime.now() + timedelta(days=1)).isoformat()}}
        }
    }
    score = TaskScorer.calculate_score(task)
    logger.info(f"Task Score (High, Due T+1): {score}")
    
    # 2. Test Capacity Manager
    tasks = [
        {"properties": {"Effort": {"select": {"name": "Deep Work"}}}},
        {"properties": {"Effort": {"select": {"name": "Admin"}}}}
    ]
    report = CapacityManager.check_capacity(tasks)
    logger.info(f"Capacity Report: {report}")
    
    # 3. Test Emotional Analyzer
    text = "I am feeling very anxious about the deadline."
    state = EmotionalAnalyzer.analyze(text)
    logger.info(f"Emotional Analysis ('{text}'): {state}")

from domains.strategy.alignment import AlignmentEngine
from domains.financial.engine import RunwayEngine, SubscriptionSniper

def test_strategy_finance():
    logger.info("--- Testing Strategy & Finance Logic ---")
    
    # 1. Test Alignment Engine (Orphan Detection)
    projects = [{"id": "p1", "properties": {"Objective": {"relation": []}}}] # Orphan
    objectives = [{"id": "o1"}]
    orphans = AlignmentEngine.detect_orphans(projects, objectives)
    logger.info(f"Orphans Detected: {len(orphans)} (Expected 1)")
    
    # 2. Test Runway Engine
    transactions = [
        {"properties": {"Amount": {"number": 100}, "Date": {"date": {"start": datetime.now().isoformat()}}, "Type": {"select": {"name": "Expense"}}}},
        {"properties": {"Amount": {"number": 200}, "Date": {"date": {"start": datetime.now().isoformat()}}, "Type": {"select": {"name": "Expense"}}}},
        {"properties": {"Amount": {"number": 300}, "Date": {"date": {"start": (datetime.now() - timedelta(days=60)).isoformat()}}, "Type": {"select": {"name": "Expense"}}}}
    ]
    burn_rate = RunwayEngine.calculate_burn_rate(transactions)
    logger.info(f"Burn Rate: ${burn_rate}/mo (Expected ~200)")
    
    runway = RunwayEngine.calculate_runway(1000, burn_rate)
    logger.info(f"Runway: {runway} months")
    
    # 3. Test Subscription Sniper
    target_date = (datetime.now() + timedelta(days=3)).date().isoformat()
    subs = [{"properties": {"Name": {"title": [{"text": {"content": "Netflix"}}]}, "Renewal Date": {"date": {"start": target_date}}, "Cost": {"number": 15}}}]
    alerts = SubscriptionSniper.check_renewals(subs)
    logger.info(f"Subscription Alerts: {len(alerts)} (Expected 1)")

from domains.socio_relational.engine import SocialGravityEngine
from domains.temporal.analytics import FlowStateEngine

def test_social_temporal():
    logger.info("--- Testing Social & Temporal Logic ---")
    
    # 1. Test Social Gravity
    # Tier 1 (7 days decay). Last contact 10 days ago.
    last_contact = (datetime.now() - timedelta(days=10)).date().isoformat()
    is_decayed = SocialGravityEngine.calculate_decay(last_contact, "Tier 1")
    logger.info(f"Social Decay (Tier 1, 10 days): {is_decayed} (Expected True)")
    
    # 2. Test Chronotype
    # Mock logs: 5 deep work sessions at 10 AM
    logs = []
    for _ in range(5):
        logs.append({
            "properties": {
                "Tags": {"multi_select": [{"name": "Deep Work"}]},
                "Start Time": {"date": {"start": "2023-01-01T10:00:00"}}
            }
        })
    chronotype = FlowStateEngine.analyze_chronotype(logs)
    logger.info(f"Chronotype: {chronotype} (Expected Lark)")

if __name__ == "__main__":
    logger.info("Starting Verification...")
    try:
        Config.validate()
    except Exception as e:
        logger.error(f"Config Validation Failed: {e}")
    
    test_logic()
    test_strategy_finance()
    test_social_temporal()
    # test_notion()
    # test_telegram()
    
    logger.info("Verification Complete.")
    sys.exit(0)

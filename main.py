import logging
import sys
import time
from core.config import Config
from core.scheduler import Scheduler
from core.nexus import Nexus
# Import Gateways to register them
# from gateways.telegram_bot import TelegramBot
# from gateways.notion_gateway import NotionGateway

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("TitanLifeOS")

def main():
    logger.info("Initializing Titan LifeOS...")
    
    try:
        # 1. Validate Config
        Config.validate()
        
        # 2. Initialize Gateways (TODO: Uncomment when implemented)
        # telegram_bot = TelegramBot()
        # notion_gateway = NotionGateway()
        
        # 3. Start Scheduler (Blocking Loop)
        scheduler = Scheduler()
        scheduler.start()
        
    except KeyboardInterrupt:
        logger.info("Shutting down Titan LifeOS...")
    except Exception as e:
        logger.critical(f"Fatal Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

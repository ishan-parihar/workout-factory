import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

class Config:
    # Notion
    NOTION_TOKEN = os.getenv("NOTION_TOKEN")
    NOTION_TASK_DB_ID = os.getenv("NOTION_TASK_DB_ID")
    NOTION_JOURNAL_DB_ID = os.getenv("NOTION_JOURNAL_DB_ID")
    NOTION_SHADOW_WORK_DB_ID = os.getenv("NOTION_SHADOW_WORK_DB_ID")
    NOTION_STRATEGY_DB_ID = os.getenv("NOTION_STRATEGY_DB_ID")
    NOTION_FINANCE_DB_ID = os.getenv("NOTION_FINANCE_DB_ID")

    # Telegram
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

    # OpenAI
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

    # System
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    TIMEZONE = os.getenv("TIMEZONE", "Asia/Kolkata")

    @classmethod
    def validate(cls):
        """Check for critical missing configuration."""
        missing = []
        if not cls.NOTION_TOKEN: missing.append("NOTION_TOKEN")
        if not cls.TELEGRAM_BOT_TOKEN: missing.append("TELEGRAM_BOT_TOKEN")
        
        if missing:
            raise ValueError(f"Missing critical environment variables: {', '.join(missing)}")

import logging
import threading
import asyncio
from telegram import Update, Bot
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
from core.config import Config
from core.nexus import Nexus

logger = logging.getLogger(__name__)

class TelegramBot:
    """
    The Interface of Titan LifeOS.
    Handles user interaction via Telegram.
    """
    
    def __init__(self):
        if not Config.TELEGRAM_BOT_TOKEN:
            logger.warning("Telegram Token not found. Bot disabled.")
            return

        self.application = ApplicationBuilder().token(Config.TELEGRAM_BOT_TOKEN).build()
        self._setup_handlers()
        
        # Subscribe to events
        Nexus.subscribe("morning_briefing", self._send_morning_briefing)
        Nexus.subscribe("morning_journal_check", self._send_journal_nudge)
        Nexus.subscribe("notify_user", self._send_notification)

        # Start polling in a separate thread
        self.thread = threading.Thread(target=self._run_polling, daemon=True)
        self.thread.start()

    def _setup_handlers(self):
        start_handler = CommandHandler('start', self._start)
        task_handler = CommandHandler('task', self._handle_task_command)
        journal_handler = CommandHandler('journal', self._handle_journal_command)
        msg_handler = MessageHandler(filters.TEXT & (~filters.COMMAND), self._handle_message)
        
        self.application.add_handler(start_handler)
        self.application.add_handler(task_handler)
        self.application.add_handler(journal_handler)
        self.application.add_handler(msg_handler)

    async def _handle_task_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        text = " ".join(context.args)
        if not text:
            await update.message.reply_text("Usage: /task <task description>")
            return
        Nexus.publish("user_message", {"user_id": update.effective_user.id, "text": text, "type": "task"})
        await update.message.reply_text("Task received.")

    async def _handle_journal_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        text = " ".join(context.args)
        if not text:
            await update.message.reply_text("Usage: /journal <entry>")
            return
        Nexus.publish("user_message", {"user_id": update.effective_user.id, "text": text, "type": "journal"})
        await update.message.reply_text("Journal entry logged.")

    def _run_polling(self):
        logger.info("Telegram Bot polling started...")
        asyncio.set_event_loop(asyncio.new_event_loop())
        self.application.run_polling()

    async def _start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await context.bot.send_message(chat_id=update.effective_chat.id, text="Titan LifeOS Online. Systems Nominal.")

    async def _handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        text = update.message.text
        user_id = update.effective_user.id
        logger.info(f"Received message from {user_id}: {text}")
        
        # Default to journal if no command
        Nexus.publish("user_message", {"user_id": user_id, "text": text, "type": "journal"})

    # --- Event Handlers ---

    def _send_morning_briefing(self, payload=None):
        self._send_sync("Good morning, Sir. Initializing daily briefing protocol...")

    def _send_journal_nudge(self, payload=None):
        self._send_sync("Sir, the morning journal is empty. Shall we log it now?")

    def _send_notification(self, payload):
        if isinstance(payload, str):
            text = payload
        else:
            text = payload.get("text", "Alert")
        self._send_sync(text)

    def _send_sync(self, text: str):
        """Helper to send message from non-async context"""
        if not Config.TELEGRAM_CHAT_ID:
            logger.warning("TELEGRAM_CHAT_ID not set. Cannot send message.")
            return
            
        try:
            # This is a bit hacky for python-telegram-bot v20+ in a sync context
            # Ideally we should use the async loop, but for this architecture:
            asyncio.run(self.application.bot.send_message(chat_id=Config.TELEGRAM_CHAT_ID, text=text))
        except Exception as e:
            logger.error(f"Failed to send Telegram message: {e}")

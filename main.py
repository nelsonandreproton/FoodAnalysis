import logging

from config import TELEGRAM_BOT_TOKEN, TELEGRAM_USER_ID
from database import init_db
from scheduler import setup_scheduler
from telegram_handler import build_application

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def main():
    if not TELEGRAM_BOT_TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN não configurado. Copia .env.example para .env e preenche.")
    if not TELEGRAM_USER_ID:
        raise ValueError("TELEGRAM_USER_ID não configurado.")

    init_db()
    logger.info("Base de dados iniciada.")

    app = build_application(TELEGRAM_BOT_TOKEN)

    scheduler = setup_scheduler(app.bot)
    scheduler.start()
    logger.info("Scheduler iniciado.")

    logger.info(f"Bot a iniciar (user autorizado: {TELEGRAM_USER_ID})...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()

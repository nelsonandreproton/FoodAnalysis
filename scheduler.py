import logging
from datetime import date, timedelta

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from telegram import Bot

from config import TELEGRAM_USER_ID, WEEKLY_SUMMARY_HOUR
from database import get_db
from weekly_summary_service import compute_weekly_summary, format_weekly_summary

logger = logging.getLogger(__name__)


async def send_weekly_summary(bot: Bot):
    today = date.today()  # Monday
    sunday = today - timedelta(days=1)

    db = get_db()
    days = db.get_last_n_days(sunday, 7)

    if not days:
        logger.info("Weekly summary: no data for the past 7 days.")
        return

    # Only send if Sunday was closed and has metrics
    last_day = days[-1]
    if not last_day.day_closed:
        logger.info("Weekly summary: last day not closed, skipping.")
        return

    summary = compute_weekly_summary(days)
    if summary is None:
        return

    text = format_weekly_summary(summary)
    await bot.send_message(chat_id=TELEGRAM_USER_ID, text=text, parse_mode="Markdown")
    logger.info("Weekly summary sent.")


def setup_scheduler(bot: Bot) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        send_weekly_summary,
        trigger="cron",
        day_of_week="mon",
        hour=WEEKLY_SUMMARY_HOUR,
        minute=0,
        args=[bot],
        id="weekly_summary",
    )
    return scheduler

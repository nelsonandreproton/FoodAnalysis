import logging
from datetime import date, datetime

from telegram import Update
from telegram.ext import Application, ContextTypes, MessageHandler, filters

from config import TELEGRAM_USER_ID
from database import Database, get_db
from message_classifier import MessageType, classify_message
from metrics_service import apply_morning_metrics
from models import Meal
from nutrition_service import NutritionNotFoundError, NutritionData, fetch_nutrition

logger = logging.getLogger(__name__)


def _authorized(update: Update) -> bool:
    return update.effective_user.id == TELEGRAM_USER_ID


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _authorized(update):
        return

    text = update.message.text or ""
    parsed = classify_message(text)

    db = get_db()
    today = date.today()

    if parsed.type == MessageType.FOOD_LOG:
        await _handle_food_log(update, db, parsed.food_items, today)
    elif parsed.type == MessageType.END_OF_DAY:
        await _handle_end_of_day(update, db, today)
    elif parsed.type == MessageType.MORNING_METRICS:
        await _handle_morning_metrics(update, db, parsed, today)
    else:
        await update.message.reply_text(
            "Não percebi. Podes dizer algo como:\n"
            "• _comi 200g de frango e arroz_\n"
            "• _terminei o dia_\n"
            "• _dormi 7:30, 650 calorias ativas, 1800 calorias em repouso_",
            parse_mode="Markdown",
        )


async def _handle_food_log(update, db: Database, food_items, today: date):
    results = []
    errors = []

    for item in food_items:
        try:
            nutrition = fetch_nutrition(item.name, item.quantity_g)
            meal = Meal(
                timestamp=datetime.utcnow(),
                date=today,
                description=f"{item.quantity_g:.0f}g de {item.name}",
                calories=nutrition.calories,
                protein=nutrition.protein,
                carbohydrates=nutrition.carbohydrates,
                fat=nutrition.fat,
                fiber=nutrition.fiber,
            )
            db.add_meal(meal)
            results.append((item, nutrition))
        except NutritionNotFoundError:
            errors.append(item.name)
        except Exception as e:
            logger.error(f"Erro a buscar nutrição para {item.name}: {e}")
            errors.append(item.name)

    if not results and errors:
        await update.message.reply_text(
            f"Não encontrei informação nutricional para: {', '.join(errors)}"
        )
        return

    daily = db.get_or_create_daily_metrics(today)

    lines = ["*Refeição registada* ✅\n"]
    for item, nutrition in results:
        lines.append(
            f"• *{item.name}* ({item.quantity_g:.0f}g): "
            f"{nutrition.calories:.0f} kcal | "
            f"P: {nutrition.protein:.1f}g | "
            f"HC: {nutrition.carbohydrates:.1f}g | "
            f"G: {nutrition.fat:.1f}g"
        )

    if errors:
        lines.append(f"\n⚠️ Não encontrado: {', '.join(errors)}")

    lines += [
        "",
        "*Total do dia* 📊",
        f"🔥 Calorias: {daily.total_calories:.0f} kcal",
        f"💪 Proteína: {daily.total_protein:.1f}g",
        f"🍞 Hidratos: {daily.total_carbohydrates:.1f}g",
        f"🧈 Gordura: {daily.total_fat:.1f}g",
    ]

    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def _handle_end_of_day(update, db: Database, today: date):
    record = db.close_day(today)

    msg = (
        f"*Dia encerrado* 🌙\n\n"
        f"*Resumo de {today.strftime('%d/%m/%Y')}*\n"
        f"🔥 Calorias: {record.total_calories:.0f} kcal\n"
        f"💪 Proteína: {record.total_protein:.1f}g\n"
        f"🍞 Hidratos: {record.total_carbohydrates:.1f}g\n"
        f"🧈 Gordura: {record.total_fat:.1f}g\n"
        f"🌿 Fibra: {record.total_fiber:.1f}g\n\n"
        f"Amanhã de manhã envia os teus dados de sono e gasto energético!"
    )
    await update.message.reply_text(msg, parse_mode="Markdown")


async def _handle_morning_metrics(update, db: Database, parsed, today: date):
    result = apply_morning_metrics(
        db=db,
        today=today,
        sleep_hours=parsed.sleep_hours,
        active_calories=parsed.active_calories,
        resting_calories=parsed.resting_calories,
    )

    if result is None:
        await update.message.reply_text(
            "Não encontrei dados do dia anterior. Certifica-te de que encerraste o dia com 'terminei o dia'."
        )
        return

    h = int(result.sleep_hours)
    m = int((result.sleep_hours - h) * 60)
    deficit_sign = "+" if result.deficit < 0 else ""

    msg = (
        f"*Métricas matinais registadas* 🌅\n\n"
        f"😴 Sono: {h}h{m:02d}m\n"
        f"⚡ Gasto total (TEE): {result.tee:.0f} kcal\n"
        f"  • Ativas: {result.active_calories:.0f} kcal\n"
        f"  • Repouso: {result.resting_calories:.0f} kcal\n\n"
        f"📉 Défice calórico: {result.deficit:.0f} kcal ({result.deficit_pct:.1f}%)\n"
    )

    if result.deficit > 0:
        msg += "\n✅ Estás em défice calórico!"
    elif result.deficit < 0:
        msg += f"\n⚠️ Estás em superávit calórico ({abs(result.deficit):.0f} kcal acima do TEE)."
    else:
        msg += "\n➡️ Consumo igual ao gasto."

    await update.message.reply_text(msg, parse_mode="Markdown")


def build_application(token: str) -> Application:
    app = Application.builder().token(token).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    return app

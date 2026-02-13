from dataclasses import dataclass
from typing import Optional


@dataclass
class WeeklySummary:
    total_calories: float
    avg_calories: float
    total_protein: float
    total_carbohydrates: float
    total_fat: float
    total_deficit: float
    avg_deficit: Optional[float]
    avg_sleep: Optional[float]


def compute_weekly_summary(days: list) -> Optional[WeeklySummary]:
    if not days:
        return None

    n = len(days)
    total_calories = sum(d.total_calories for d in days)
    total_protein = sum(d.total_protein for d in days)
    total_carbohydrates = sum(d.total_carbohydrates for d in days)
    total_fat = sum(d.total_fat for d in days)

    days_with_deficit = [d for d in days if d.caloric_deficit is not None]
    total_deficit = sum(d.caloric_deficit for d in days_with_deficit)
    avg_deficit = (total_deficit / len(days_with_deficit)) if days_with_deficit else None

    days_with_sleep = [d for d in days if d.sleep_hours is not None]
    avg_sleep = (
        sum(d.sleep_hours for d in days_with_sleep) / len(days_with_sleep)
        if days_with_sleep
        else None
    )

    return WeeklySummary(
        total_calories=total_calories,
        avg_calories=total_calories / n,
        total_protein=total_protein,
        total_carbohydrates=total_carbohydrates,
        total_fat=total_fat,
        total_deficit=total_deficit,
        avg_deficit=avg_deficit,
        avg_sleep=avg_sleep,
    )


def format_weekly_summary(summary: WeeklySummary) -> str:
    lines = [
        "📊 *Resumo Semanal*",
        "",
        f"🔥 Calorias totais: {summary.total_calories:.0f} kcal",
        f"📈 Média diária: {summary.avg_calories:.0f} kcal",
        f"💪 Proteína total: {summary.total_protein:.1f}g",
        f"🍞 Hidratos total: {summary.total_carbohydrates:.1f}g",
        f"🧈 Gordura total: {summary.total_fat:.1f}g",
    ]

    if summary.avg_deficit is not None:
        lines += [
            "",
            f"⚡ Défice total: {summary.total_deficit:.0f} kcal",
            f"📉 Défice médio: {summary.avg_deficit:.0f} kcal/dia",
        ]

    if summary.avg_sleep is not None:
        h = int(summary.avg_sleep)
        m = int((summary.avg_sleep - h) * 60)
        lines.append(f"😴 Sono médio: {h}h{m:02d}m")

    return "\n".join(lines)

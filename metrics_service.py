from dataclasses import dataclass
from datetime import date, timedelta
from typing import Optional


@dataclass
class MetricsResult:
    tee: float
    deficit: float
    deficit_pct: float
    sleep_hours: float
    active_calories: float
    resting_calories: float


def compute_tee_and_deficit(
    active_calories: float,
    resting_calories: float,
    total_consumed: float,
) -> MetricsResult:
    tee = active_calories + resting_calories
    deficit = tee - total_consumed
    deficit_pct = (deficit / tee * 100) if tee > 0 else 0.0

    return MetricsResult(
        tee=tee,
        deficit=deficit,
        deficit_pct=deficit_pct,
        sleep_hours=0.0,  # filled by caller
        active_calories=active_calories,
        resting_calories=resting_calories,
    )


def apply_morning_metrics(
    db,
    today: date,
    sleep_hours: float,
    active_calories: float,
    resting_calories: float,
) -> Optional[MetricsResult]:
    previous_day = today - timedelta(days=1)
    record = db.get_daily_metrics(previous_day)

    if record is None:
        return None

    result = compute_tee_and_deficit(
        active_calories=active_calories,
        resting_calories=resting_calories,
        total_consumed=record.total_calories or 0.0,
    )
    result.sleep_hours = sleep_hours

    record.sleep_hours = sleep_hours
    record.active_calories = active_calories
    record.resting_calories = resting_calories
    record.total_energy_expenditure = result.tee
    record.caloric_deficit = result.deficit
    record.caloric_deficit_percentage = result.deficit_pct

    db.update_daily_metrics(record)
    return result

import pytest
from datetime import date
from unittest.mock import MagicMock
from weekly_summary_service import compute_weekly_summary, WeeklySummary


def make_day(calories, protein, carbs, fat, deficit, sleep):
    d = MagicMock()
    d.total_calories = calories
    d.total_protein = protein
    d.total_carbohydrates = carbs
    d.total_fat = fat
    d.caloric_deficit = deficit
    d.sleep_hours = sleep
    d.day_closed = True
    return d


SEVEN_DAYS = [
    make_day(2000, 150, 200, 70, 400, 7.5),
    make_day(1800, 140, 180, 65, 600, 8.0),
    make_day(2100, 160, 220, 75, 350, 7.0),
    make_day(1900, 145, 190, 68, 550, 7.5),
    make_day(2200, 170, 230, 80, 250, 6.5),
    make_day(2050, 155, 210, 72, 400, 8.0),
    make_day(1950, 148, 195, 69, 500, 7.0),  # Sunday (last day)
]


class TestComputeWeeklySummary:
    def test_total_calories(self):
        summary = compute_weekly_summary(SEVEN_DAYS)
        expected = sum(d.total_calories for d in SEVEN_DAYS)
        assert summary.total_calories == pytest.approx(expected)

    def test_average_calories(self):
        summary = compute_weekly_summary(SEVEN_DAYS)
        expected = sum(d.total_calories for d in SEVEN_DAYS) / 7
        assert summary.avg_calories == pytest.approx(expected)

    def test_total_protein(self):
        summary = compute_weekly_summary(SEVEN_DAYS)
        expected = sum(d.total_protein for d in SEVEN_DAYS)
        assert summary.total_protein == pytest.approx(expected)

    def test_total_carbohydrates(self):
        summary = compute_weekly_summary(SEVEN_DAYS)
        expected = sum(d.total_carbohydrates for d in SEVEN_DAYS)
        assert summary.total_carbohydrates == pytest.approx(expected)

    def test_total_fat(self):
        summary = compute_weekly_summary(SEVEN_DAYS)
        expected = sum(d.total_fat for d in SEVEN_DAYS)
        assert summary.total_fat == pytest.approx(expected)

    def test_total_deficit(self):
        summary = compute_weekly_summary(SEVEN_DAYS)
        expected = sum(d.caloric_deficit for d in SEVEN_DAYS)
        assert summary.total_deficit == pytest.approx(expected)

    def test_average_deficit(self):
        summary = compute_weekly_summary(SEVEN_DAYS)
        days_with_deficit = [d for d in SEVEN_DAYS if d.caloric_deficit is not None]
        expected = sum(d.caloric_deficit for d in days_with_deficit) / len(days_with_deficit)
        assert summary.avg_deficit == pytest.approx(expected)

    def test_average_sleep(self):
        summary = compute_weekly_summary(SEVEN_DAYS)
        days_with_sleep = [d for d in SEVEN_DAYS if d.sleep_hours is not None]
        expected = sum(d.sleep_hours for d in days_with_sleep) / len(days_with_sleep)
        assert summary.avg_sleep == pytest.approx(expected)

    def test_returns_weekly_summary_type(self):
        summary = compute_weekly_summary(SEVEN_DAYS)
        assert isinstance(summary, WeeklySummary)

    def test_empty_days_returns_none(self):
        summary = compute_weekly_summary([])
        assert summary is None

    def test_handles_none_deficit(self):
        days = list(SEVEN_DAYS)
        days[0] = make_day(2000, 150, 200, 70, None, 7.5)
        # Should not crash, averages computed over days with data
        summary = compute_weekly_summary(days)
        days_with_deficit = [d for d in days if d.caloric_deficit is not None]
        expected_avg = sum(d.caloric_deficit for d in days_with_deficit) / len(days_with_deficit)
        assert summary.avg_deficit == pytest.approx(expected_avg)

    def test_handles_none_sleep(self):
        days = list(SEVEN_DAYS)
        days[0] = make_day(2000, 150, 200, 70, 400, None)
        summary = compute_weekly_summary(days)
        days_with_sleep = [d for d in days if d.sleep_hours is not None]
        expected_avg = sum(d.sleep_hours for d in days_with_sleep) / len(days_with_sleep)
        assert summary.avg_sleep == pytest.approx(expected_avg)

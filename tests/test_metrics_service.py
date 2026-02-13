import pytest
from datetime import date
from unittest.mock import MagicMock
from metrics_service import compute_tee_and_deficit, apply_morning_metrics, MetricsResult


class TestComputeTeeAndDeficit:
    def test_basic_computation(self):
        result = compute_tee_and_deficit(
            active_calories=650,
            resting_calories=1800,
            total_consumed=2000,
        )
        assert result.tee == pytest.approx(2450)
        assert result.deficit == pytest.approx(450)
        assert result.deficit_pct == pytest.approx(450 / 2450 * 100)

    def test_zero_deficit_when_consumed_equals_tee(self):
        result = compute_tee_and_deficit(
            active_calories=500,
            resting_calories=1500,
            total_consumed=2000,
        )
        assert result.tee == pytest.approx(2000)
        assert result.deficit == pytest.approx(0)
        assert result.deficit_pct == pytest.approx(0)

    def test_negative_deficit_surplus(self):
        result = compute_tee_and_deficit(
            active_calories=300,
            resting_calories=1500,
            total_consumed=2500,
        )
        assert result.deficit == pytest.approx(-700)

    def test_deficit_percentage_precision(self):
        result = compute_tee_and_deficit(
            active_calories=650,
            resting_calories=1800,
            total_consumed=1960,
        )
        expected_pct = (2450 - 1960) / 2450 * 100
        assert result.deficit_pct == pytest.approx(expected_pct)


class TestApplyMorningMetrics:
    def test_associates_with_previous_day(self):
        mock_db = MagicMock()
        mock_day = MagicMock()
        mock_day.total_calories = 2000.0
        mock_db.get_daily_metrics.return_value = mock_day

        today = date(2024, 1, 15)
        expected_prev = date(2024, 1, 14)

        apply_morning_metrics(
            db=mock_db,
            today=today,
            sleep_hours=7.5,
            active_calories=650,
            resting_calories=1800,
        )

        mock_db.get_daily_metrics.assert_called_once_with(expected_prev)

    def test_saves_computed_values(self):
        mock_db = MagicMock()
        mock_day = MagicMock()
        mock_day.total_calories = 2000.0
        mock_db.get_daily_metrics.return_value = mock_day

        result = apply_morning_metrics(
            db=mock_db,
            today=date(2024, 1, 15),
            sleep_hours=7.5,
            active_calories=650,
            resting_calories=1800,
        )

        assert result.tee == pytest.approx(2450)
        assert result.deficit == pytest.approx(450)
        mock_db.update_daily_metrics.assert_called_once()

    def test_returns_none_when_no_previous_day(self):
        mock_db = MagicMock()
        mock_db.get_daily_metrics.return_value = None

        result = apply_morning_metrics(
            db=mock_db,
            today=date(2024, 1, 15),
            sleep_hours=7.5,
            active_calories=650,
            resting_calories=1800,
        )

        assert result is None

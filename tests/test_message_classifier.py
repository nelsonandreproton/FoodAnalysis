import pytest
from message_classifier import classify_message, MessageType, ParsedMessage, FoodItem


class TestClassifyFoodLog:
    def test_comi_single_food(self):
        result = classify_message("comi frango")
        assert result.type == MessageType.FOOD_LOG
        assert len(result.food_items) == 1
        assert result.food_items[0].name == "frango"
        assert result.food_items[0].quantity_g == 100

    def test_comi_with_quantity(self):
        result = classify_message("comi 200g de frango")
        assert result.type == MessageType.FOOD_LOG
        assert result.food_items[0].name == "frango"
        assert result.food_items[0].quantity_g == 200

    def test_almoco_trigger(self):
        result = classify_message("almoço arroz e feijão")
        assert result.type == MessageType.FOOD_LOG
        assert len(result.food_items) == 2

    def test_jantar_trigger(self):
        result = classify_message("jantar sopa de legumes")
        assert result.type == MessageType.FOOD_LOG

    def test_pequeno_almoco_trigger(self):
        result = classify_message("pequeno almoço iogurte")
        assert result.type == MessageType.FOOD_LOG

    def test_multiple_foods_with_e(self):
        result = classify_message("comi 150g de arroz e 100g de frango")
        assert result.type == MessageType.FOOD_LOG
        names = [f.name for f in result.food_items]
        quantities = [f.quantity_g for f in result.food_items]
        assert "arroz" in names
        assert "frango" in names
        assert 150 in quantities
        assert 100 in quantities

    def test_quantity_without_g_suffix(self):
        result = classify_message("comi 300 gramas de massa")
        assert result.type == MessageType.FOOD_LOG
        assert result.food_items[0].quantity_g == 300

    def test_default_quantity_100g(self):
        result = classify_message("comi banana")
        assert result.food_items[0].quantity_g == 100

    def test_case_insensitive(self):
        result = classify_message("COMI ARROZ")
        assert result.type == MessageType.FOOD_LOG

    def test_almoco_accent_variations(self):
        result = classify_message("Almoço com frango")
        assert result.type == MessageType.FOOD_LOG


class TestClassifyEndOfDay:
    def test_terminei_o_dia(self):
        result = classify_message("terminei o dia")
        assert result.type == MessageType.END_OF_DAY

    def test_terminei_o_dia_case_insensitive(self):
        result = classify_message("Terminei o Dia")
        assert result.type == MessageType.END_OF_DAY

    def test_terminei_o_dia_with_extra_text(self):
        result = classify_message("terminei o dia hoje")
        assert result.type == MessageType.END_OF_DAY


class TestClassifyMorningMetrics:
    def test_full_morning_metrics(self):
        result = classify_message("dormi 7:30, 650 calorias ativas, 1800 calorias em repouso")
        assert result.type == MessageType.MORNING_METRICS
        assert result.sleep_hours == pytest.approx(7.5)
        assert result.active_calories == 650
        assert result.resting_calories == 1800

    def test_sleep_format_hhmm(self):
        result = classify_message("dormi 8:00, 500 calorias ativas, 1700 calorias em repouso")
        assert result.type == MessageType.MORNING_METRICS
        assert result.sleep_hours == pytest.approx(8.0)

    def test_sleep_minutes_conversion(self):
        result = classify_message("dormi 6:45, 400 calorias ativas, 1600 calorias em repouso")
        assert result.type == MessageType.MORNING_METRICS
        assert result.sleep_hours == pytest.approx(6.75)

    def test_dormi_trigger_only(self):
        result = classify_message("dormi bem")
        assert result.type != MessageType.MORNING_METRICS

    def test_missing_resting_calories(self):
        result = classify_message("dormi 7:00, 500 calorias ativas")
        assert result.type != MessageType.MORNING_METRICS


class TestClassifyUnknown:
    def test_random_message(self):
        result = classify_message("olá, como estás?")
        assert result.type == MessageType.UNKNOWN

    def test_empty_message(self):
        result = classify_message("")
        assert result.type == MessageType.UNKNOWN

    def test_unrelated_food_mention(self):
        result = classify_message("gosto de frango mas não comi hoje")
        assert result.type == MessageType.UNKNOWN

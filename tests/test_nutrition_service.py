import pytest
from unittest.mock import patch, MagicMock
from nutrition_service import fetch_nutrition, NutritionData, NutritionNotFoundError


MOCK_OFF_RESPONSE = {
    "products": [
        {
            "product_name": "Frango",
            "nutriments": {
                "energy-kcal_100g": 165.0,
                "proteins_100g": 31.0,
                "carbohydrates_100g": 0.0,
                "fat_100g": 3.6,
                "fiber_100g": 0.0,
            },
        }
    ]
}

MOCK_OFF_RESPONSE_MISSING_FIELDS = {
    "products": [
        {
            "product_name": "Produto Incompleto",
            "nutriments": {
                "energy-kcal_100g": 200.0,
                # proteins, carbs, fat, fiber missing
            },
        }
    ]
}

MOCK_OFF_EMPTY = {"products": []}


class TestFetchNutrition:
    def test_returns_nutrition_data_for_known_food(self):
        with patch("nutrition_service.requests.get") as mock_get:
            mock_get.return_value.json.return_value = MOCK_OFF_RESPONSE
            mock_get.return_value.raise_for_status = MagicMock()

            result = fetch_nutrition("frango", quantity_g=100)

        assert isinstance(result, NutritionData)
        assert result.calories == pytest.approx(165.0)
        assert result.protein == pytest.approx(31.0)
        assert result.carbohydrates == pytest.approx(0.0)
        assert result.fat == pytest.approx(3.6)
        assert result.fiber == pytest.approx(0.0)

    def test_scales_by_quantity(self):
        with patch("nutrition_service.requests.get") as mock_get:
            mock_get.return_value.json.return_value = MOCK_OFF_RESPONSE
            mock_get.return_value.raise_for_status = MagicMock()

            result = fetch_nutrition("frango", quantity_g=200)

        assert result.calories == pytest.approx(330.0)
        assert result.protein == pytest.approx(62.0)

    def test_missing_fields_default_to_zero(self):
        with patch("nutrition_service.requests.get") as mock_get:
            mock_get.return_value.json.return_value = MOCK_OFF_RESPONSE_MISSING_FIELDS
            mock_get.return_value.raise_for_status = MagicMock()

            result = fetch_nutrition("produto incompleto", quantity_g=100)

        assert result.calories == pytest.approx(200.0)
        assert result.protein == pytest.approx(0.0)
        assert result.carbohydrates == pytest.approx(0.0)
        assert result.fat == pytest.approx(0.0)
        assert result.fiber == pytest.approx(0.0)

    def test_raises_when_no_products(self):
        with patch("nutrition_service.requests.get") as mock_get:
            mock_get.return_value.json.return_value = MOCK_OFF_EMPTY
            mock_get.return_value.raise_for_status = MagicMock()

            with pytest.raises(NutritionNotFoundError):
                fetch_nutrition("produto inexistente", quantity_g=100)

    def test_raises_on_api_failure(self):
        with patch("nutrition_service.requests.get") as mock_get:
            mock_get.side_effect = Exception("network error")

            with pytest.raises(Exception):
                fetch_nutrition("frango", quantity_g=100)

    def test_food_name_in_result(self):
        with patch("nutrition_service.requests.get") as mock_get:
            mock_get.return_value.json.return_value = MOCK_OFF_RESPONSE
            mock_get.return_value.raise_for_status = MagicMock()

            result = fetch_nutrition("frango", quantity_g=100)

        assert result.food_name == "frango"
        assert result.quantity_g == 100

    def test_portuguese_country_priority_in_request(self):
        with patch("nutrition_service.requests.get") as mock_get:
            mock_get.return_value.json.return_value = MOCK_OFF_RESPONSE
            mock_get.return_value.raise_for_status = MagicMock()

            fetch_nutrition("frango", quantity_g=100)

        call_kwargs = mock_get.call_args
        # Should include country filter for Portugal
        assert "pt" in str(call_kwargs).lower() or "portugal" in str(call_kwargs).lower()

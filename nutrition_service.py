from dataclasses import dataclass
import requests


OPEN_FOOD_FACTS_URL = "https://world.openfoodfacts.org/cgi/search.pl"


class NutritionNotFoundError(Exception):
    pass


@dataclass
class NutritionData:
    food_name: str
    quantity_g: float
    calories: float
    protein: float
    carbohydrates: float
    fat: float
    fiber: float


def fetch_nutrition(food_name: str, quantity_g: float) -> NutritionData:
    params = {
        "search_terms": food_name,
        "search_simple": 1,
        "action": "process",
        "json": 1,
        "page_size": 10,
        "tagtype_0": "countries",
        "tag_contains_0": "contains",
        "tag_0": "pt",  # Prioritize Portuguese products
    }

    response = requests.get(OPEN_FOOD_FACTS_URL, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    products = data.get("products", [])

    # Try Portuguese products first, then fall back to any product
    product = _pick_best_product(products)

    if product is None:
        # Retry without country filter
        params_fallback = {
            "search_terms": food_name,
            "search_simple": 1,
            "action": "process",
            "json": 1,
            "page_size": 5,
        }
        response = requests.get(OPEN_FOOD_FACTS_URL, params=params_fallback, timeout=10)
        response.raise_for_status()
        data = response.json()
        products = data.get("products", [])
        product = _pick_best_product(products)

    if product is None:
        raise NutritionNotFoundError(f"Produto não encontrado: {food_name}")

    nutriments = product.get("nutriments", {})
    factor = quantity_g / 100.0

    return NutritionData(
        food_name=food_name,
        quantity_g=quantity_g,
        calories=_safe_float(nutriments.get("energy-kcal_100g", 0)) * factor,
        protein=_safe_float(nutriments.get("proteins_100g", 0)) * factor,
        carbohydrates=_safe_float(nutriments.get("carbohydrates_100g", 0)) * factor,
        fat=_safe_float(nutriments.get("fat_100g", 0)) * factor,
        fiber=_safe_float(nutriments.get("fiber_100g", 0)) * factor,
    )


def _pick_best_product(products: list) -> dict | None:
    for product in products:
        nutriments = product.get("nutriments", {})
        if nutriments.get("energy-kcal_100g") is not None:
            return product
    return None


def _safe_float(value) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0

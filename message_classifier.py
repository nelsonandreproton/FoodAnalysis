import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class MessageType(Enum):
    FOOD_LOG = "food_log"
    END_OF_DAY = "end_of_day"
    MORNING_METRICS = "morning_metrics"
    UNKNOWN = "unknown"


@dataclass
class FoodItem:
    name: str
    quantity_g: float = 100.0


@dataclass
class ParsedMessage:
    type: MessageType
    food_items: list[FoodItem] = field(default_factory=list)
    sleep_hours: Optional[float] = None
    active_calories: Optional[float] = None
    resting_calories: Optional[float] = None


# Patterns
_FOOD_TRIGGERS = re.compile(
    r"^(comi|pequeno[\s\-]almo[çc]o|almo[çc]o|jantar)\b",
    re.IGNORECASE,
)

_END_OF_DAY = re.compile(r"terminei\s+o\s+dia", re.IGNORECASE)

# Matches: "dormi 7:30, 650 calorias ativas, 1800 calorias em repouso"
_MORNING_METRICS = re.compile(
    r"dormi\s+(\d{1,2}):(\d{2}).*?(\d+)\s+calorias?\s+ativas?.*?(\d+)\s+calorias?\s+em\s+repouso",
    re.IGNORECASE | re.DOTALL,
)

# Matches: "200g de frango", "150 gramas de arroz", "frango" (no qty)
_FOOD_ITEM = re.compile(
    r"(\d+(?:\.\d+)?)\s*(?:g|gramas?)\s+(?:de\s+)?([a-záàâãéèêíìîóòôõúùûçñ\s]+?)(?=\s+e\s+\d|\s+e\s+[a-záàâãéèêíìîóòôõúùûçñ]|$)",
    re.IGNORECASE,
)

_FOOD_ITEM_NO_QTY = re.compile(
    r"(?:^|\be\s+)([a-záàâãéèêíìîóòôõúùûçñ][a-záàâãéèêíìîóòôõúùûçñ\s]+?)(?=\s+e\s+|\s*$)",
    re.IGNORECASE,
)


def _parse_food_items(text: str) -> list[FoodItem]:
    # Remove the trigger word from text
    text = _FOOD_TRIGGERS.sub("", text).strip()
    # Remove leading connector words
    text = re.sub(r"^(com|de|:)\s*", "", text, flags=re.IGNORECASE).strip()

    items = []

    # Find all items WITH quantity
    qty_matches = list(_FOOD_ITEM.finditer(text))
    matched_spans = []

    for m in qty_matches:
        qty = float(m.group(1))
        name = m.group(2).strip().rstrip(".,;")
        if name:
            items.append(FoodItem(name=name, quantity_g=qty))
            matched_spans.append(m.span())

    if items:
        return items

    # No quantities found — split by " e " and treat each as 100g item
    parts = re.split(r"\s+e\s+", text, flags=re.IGNORECASE)
    for part in parts:
        part = re.sub(r"^\d+\s*(?:g|gramas?)\s+(?:de\s+)?", "", part, flags=re.IGNORECASE)
        part = part.strip().rstrip(".,;")
        if part:
            items.append(FoodItem(name=part, quantity_g=100.0))

    return items


def classify_message(text: str) -> ParsedMessage:
    text = text.strip()

    if not text:
        return ParsedMessage(type=MessageType.UNKNOWN)

    # End of day
    if _END_OF_DAY.search(text):
        return ParsedMessage(type=MessageType.END_OF_DAY)

    # Morning metrics
    m = _MORNING_METRICS.search(text)
    if m:
        hours = int(m.group(1))
        minutes = int(m.group(2))
        sleep_hours = hours + minutes / 60
        active = float(m.group(3))
        resting = float(m.group(4))
        return ParsedMessage(
            type=MessageType.MORNING_METRICS,
            sleep_hours=sleep_hours,
            active_calories=active,
            resting_calories=resting,
        )

    # Food log
    if _FOOD_TRIGGERS.search(text):
        food_items = _parse_food_items(text)
        if food_items:
            return ParsedMessage(type=MessageType.FOOD_LOG, food_items=food_items)

    return ParsedMessage(type=MessageType.UNKNOWN)

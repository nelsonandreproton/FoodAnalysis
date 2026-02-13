
# Telegram Nutrition & Energy Deficit Tracker
## Implementation Plan for Claude Code
### Constraints: 100% Free Technologies | Single User | Portuguese Only

---

# 1. Project Goal

Build a Telegram bot that:

- Logs food intake via natural language in Portuguese.
- Retrieves nutritional data prioritizing Portuguese products (Open Food Facts).
- Maintains daily totals.
- Closes days on command.
- Records next-morning sleep and energy metrics.
- Calculates real caloric deficit.
- Automatically sends weekly summary every Monday.
- Uses only free/open-source technologies.
- Supports single Telegram user only.

---

# 2. Technology Stack (Free Only)

## Backend
- Python 3.11+
- FastAPI
- SQLAlchemy
- SQLite
- Requests
- APScheduler (for weekly summary scheduler)

## Telegram Integration
- Telegram Bot API
- Long polling (simpler than webhook)

## Nutrition Data
- Open Food Facts API
- Must prioritize Portuguese products

---

# 3. High-Level Architecture

Telegram → Bot (Long Polling) → Message Classifier → Service Layer → Database (SQLite)

Modules:

- telegram_handler.py
- message_classifier.py
- nutrition_service.py
- metrics_service.py
- weekly_summary_service.py
- database.py
- models.py
- scheduler.py
- config.py
- main.py

---

# 4. Message Types

## 4.1 Food Logging

Trigger words:
- comi
- pequeno almoço
- almoço
- jantar

Behavior:
- Extract food items
- Default quantity to 100g if not specified
- Fetch nutritional data
- Store meal
- Update daily totals
- Return meal + updated daily totals

---

## 4.2 End of Day

Trigger:
- "terminei o dia"

Behavior:
- Aggregate daily totals
- Mark day_closed = True
- Return structured summary

---

## 4.3 Morning Metrics

Example:
"dormi 7:30, 650 calorias ativas, 1800 calorias em repouso"

Rules:
- Sleep format strictly HH:MM
- Associate with previous day
- Compute:
    TEE = active + resting
    deficit = TEE - consumed
    deficit% = deficit / TEE * 100
- Store metrics
- Return structured summary

---

# 5. Data Model

## Table: meals

- id (int, pk)
- timestamp (datetime)
- date (date)
- description (text)
- calories (float)
- protein (float)
- carbohydrates (float)
- fat (float)
- fiber (float)

## Table: daily_metrics

- date (date, pk)
- total_calories (float)
- total_protein (float)
- total_carbohydrates (float)
- total_fat (float)
- total_fiber (float)
- sleep_hours (float, nullable)
- active_calories (float, nullable)
- resting_calories (float, nullable)
- total_energy_expenditure (float, nullable)
- caloric_deficit (float, nullable)
- caloric_deficit_percentage (float, nullable)
- day_closed (boolean)

---

# 6. Open Food Facts Integration

Endpoint:
https://world.openfoodfacts.org/cgi/search.pl

Requirements:
- Use JSON format
- Prioritize Portuguese products if possible
- Extract per_100g values:
    energy-kcal_100g
    proteins_100g
    carbohydrates_100g
    fat_100g
    fiber_100g
- Scale values based on quantity

Handle missing fields safely.

---

# 7. Weekly Summary

Trigger:
- Every Monday morning
- Only if Sunday was closed and metrics provided

Compute last 7 days:
- Total calories
- Average calories
- Total protein
- Total carbohydrates
- Total fat
- Total caloric deficit
- Average deficit
- Average sleep

Send structured Telegram message.

---

# 8. Scheduler

Use APScheduler:

- Weekly job every Monday at configurable hour

---

# 9. Security

- Hardcode allowed TELEGRAM_USER_ID
- Ignore all other users
- No public API endpoints

---

# 10. Error Handling

- If no food found → user-friendly message
- If API fails → graceful failure
- If deficit cannot be computed → explicit message
- Never crash on missing fields

---

# 11. Deployment (Free)

Options:
- Render Free Tier
- Railway Free Tier
- Fly.io Free Tier
- Self-hosted VPS

Use polling (no need for HTTPS webhook).

---

# 12. Future Enhancements (Not Required Now)

- Local nutrition cache
- Barcode scanning
- Export CSV
- Backup automation
- Web dashboard

---

END OF PLAN

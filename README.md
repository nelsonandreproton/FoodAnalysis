# FoodAnalysis — Telegram Nutrition & Energy Deficit Tracker

Bot Telegram para registo de alimentação e cálculo de défice calórico. 100% gratuito, em português, para uso individual.

## Funcionalidades

- Registo de refeições por linguagem natural em português
- Dados nutricionais via Open Food Facts (prioridade para produtos portugueses)
- Totais diários acumulados
- Encerramento de dia com resumo
- Registo matinal de sono e gasto calórico
- Cálculo automático de TEE e défice calórico
- Resumo semanal automático às segundas-feiras

## Instalação

```bash
pip install -r requirements.txt
cp .env.example .env
# Edita .env com o teu token e user ID
python main.py
```

## Configuração (.env)

```
TELEGRAM_BOT_TOKEN=...   # Token do BotFather
TELEGRAM_USER_ID=...     # O teu Telegram user ID
WEEKLY_SUMMARY_HOUR=8    # Hora do resumo semanal (segunda-feira)
DATABASE_URL=sqlite:///foodanalysis.db
```

## Comandos suportados

| Mensagem | Ação |
|---|---|
| `comi 200g de frango e arroz` | Regista refeição |
| `almoço 150g de massa` | Regista refeição |
| `terminei o dia` | Encerra o dia com resumo |
| `dormi 7:30, 650 calorias ativas, 1800 calorias em repouso` | Regista métricas matinais |

## Testes

```bash
pytest tests/ -v
```

## Stack

- Python 3.11+
- python-telegram-bot (long polling)
- SQLAlchemy + SQLite
- Open Food Facts API
- APScheduler

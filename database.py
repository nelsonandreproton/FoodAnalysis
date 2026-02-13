from datetime import date, datetime
from typing import Optional
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from config import DATABASE_URL
from models import Base, DailyMetrics, Meal


engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)


def init_db():
    Base.metadata.create_all(bind=engine)


class Database:
    def __init__(self, session: Session):
        self.session = session

    # --- Meals ---

    def add_meal(self, meal: Meal) -> Meal:
        self.session.add(meal)
        self.session.flush()
        self._update_daily_totals(meal.date)
        self.session.commit()
        return meal

    def get_meals_for_date(self, day: date) -> list[Meal]:
        return self.session.query(Meal).filter(Meal.date == day).all()

    # --- Daily Metrics ---

    def get_daily_metrics(self, day: date) -> Optional[DailyMetrics]:
        return self.session.get(DailyMetrics, day)

    def get_or_create_daily_metrics(self, day: date) -> DailyMetrics:
        record = self.session.get(DailyMetrics, day)
        if record is None:
            record = DailyMetrics(date=day)
            self.session.add(record)
            self.session.flush()
        return record

    def update_daily_metrics(self, metrics: DailyMetrics):
        self.session.merge(metrics)
        self.session.commit()

    def close_day(self, day: date) -> DailyMetrics:
        record = self.get_or_create_daily_metrics(day)
        record.day_closed = True
        self.session.commit()
        return record

    def get_last_n_days(self, reference_date: date, n: int) -> list[DailyMetrics]:
        from datetime import timedelta
        start = reference_date - timedelta(days=n - 1)
        return (
            self.session.query(DailyMetrics)
            .filter(DailyMetrics.date >= start, DailyMetrics.date <= reference_date)
            .order_by(DailyMetrics.date)
            .all()
        )

    # --- Internal ---

    def _update_daily_totals(self, day: date):
        meals = self.get_meals_for_date(day)
        record = self.get_or_create_daily_metrics(day)
        record.total_calories = sum(m.calories for m in meals)
        record.total_protein = sum(m.protein for m in meals)
        record.total_carbohydrates = sum(m.carbohydrates for m in meals)
        record.total_fat = sum(m.fat for m in meals)
        record.total_fiber = sum(m.fiber for m in meals)


def get_db() -> Database:
    session = SessionLocal()
    return Database(session)

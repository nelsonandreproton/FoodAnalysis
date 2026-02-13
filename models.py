from datetime import date, datetime
from sqlalchemy import Boolean, Column, Date, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class Meal(Base):
    __tablename__ = "meals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    date = Column(Date, nullable=False)
    description = Column(Text, nullable=False)
    calories = Column(Float, default=0.0)
    protein = Column(Float, default=0.0)
    carbohydrates = Column(Float, default=0.0)
    fat = Column(Float, default=0.0)
    fiber = Column(Float, default=0.0)


class DailyMetrics(Base):
    __tablename__ = "daily_metrics"

    date = Column(Date, primary_key=True)
    total_calories = Column(Float, default=0.0)
    total_protein = Column(Float, default=0.0)
    total_carbohydrates = Column(Float, default=0.0)
    total_fat = Column(Float, default=0.0)
    total_fiber = Column(Float, default=0.0)
    sleep_hours = Column(Float, nullable=True)
    active_calories = Column(Float, nullable=True)
    resting_calories = Column(Float, nullable=True)
    total_energy_expenditure = Column(Float, nullable=True)
    caloric_deficit = Column(Float, nullable=True)
    caloric_deficit_percentage = Column(Float, nullable=True)
    day_closed = Column(Boolean, default=False)

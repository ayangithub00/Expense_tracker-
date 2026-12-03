from datetime import date
from decimal import Decimal

from sqlalchemy import func , extract
from sqlalchemy.orm import Session

from app import models


def get_monthly_total(db, month: str):
    year, mon = month.split("-")
    total = (
        db.query(func.sum(models.Expense.amount))
        .filter(extract("year", models.Expense.expense_date) == int(year))
        .filter(extract("month", models.Expense.expense_date) == int(mon))
        .scalar()
    )
    return total or Decimal("0")


def get_category_totals(db: Session, start_date=None, end_date=None):
    query = (
        db.query(models.Category.name, func.sum(models.Expense.amount))
        .join(models.Expense, models.Expense.category_id == models.Category.id)
    )
    if start_date:
        query = query.filter(models.Expense.expense_date >= start_date)
    if end_date:
        query = query.filter(models.Expense.expense_date <= end_date)

    rows = query.group_by(models.Category.id, models.Category.name).all()
    return [{"category": name, "total": total} for name, total in rows]
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app import schemas
from app.crud import summary as crud
from app.database import get_db

router = APIRouter(prefix="/summary", tags=["summary"])


# Return the total spending for a given YYYY-MM month.
@router.get("/monthly", response_model=schemas.MonthlySummary)
def monthly(
    month: str = Query(pattern=r"^\d{4}-(0[1-9]|1[0-2])$"),
    db: Session = Depends(get_db),
):
    total = crud.get_monthly_total(db, month)
    return {"month": month, "total": total}


# Return total spending grouped by category for an optional date range.
@router.get("/by-category", response_model=list[schemas.CategorySummary])
def by_category(
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db),
):
    return crud.get_category_totals(db, start_date, end_date)
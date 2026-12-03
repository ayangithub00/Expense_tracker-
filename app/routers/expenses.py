from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import date

from app import models, schemas
from app.crud import expenses as crud
from app.database import get_db

router = APIRouter(prefix="/expenses", tags=["expenses"])

# Check that the given category exists or raise a 404 error.
def _check_category(db:Session , category_id:int):
    if db.get(models.Category , category_id) is None:
        raise HTTPException(status_code=404, detail="Category not found")
    

# Create a new expense after checking that its category exists.
@router.post("", response_model=schemas.ExpenseOut , status_code=201)
def create(data : schemas.ExpenseCreate , db: Session = Depends(get_db)):
    _check_category(db , data.category_id)
    return crud.create_expense(db,data)


# Fetch a single expense by ID or raise 404 if not found.
@router.get("/{expense_id}" , response_model=schemas.ExpenseOut)
def get_one(expense_id:int , db: Session = Depends(get_db)):
    expense = crud.get_expense(db,expense_id)
    if expense is None:
         raise HTTPException(status_code=404, detail="Expense not found")
    return expense

# Update only the provided fields of an existing expense.
@router.patch("/{expense_id}", response_model=schemas.ExpenseOut)
def update(expense_id: int, data: schemas.ExpenseUpdate, db: Session = Depends(get_db)):
    expense = crud.get_expense(db, expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    if data.category_id is not None:
        _check_category(db, data.category_id)
    return crud.update_expense(db, expense, data)

# Delete an existing expense by ID.
@router.delete("/{expense_id}", status_code=204)
def delete(expense_id: int, db: Session = Depends(get_db)):
    expense = crud.get_expense(db, expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    crud.delete_expense(db, expense)
         
         
# List expenses with optional date/category filters and pagination.
@router.get("", response_model=list[schemas.ExpenseOut])
def list_all(
    start_date: date | None = None,
    end_date: date | None = None,
    category_id: int | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return crud.list_expenses(
        db,
        start_date=start_date,
        end_date=end_date,
        category_id=category_id,
        offset=(page - 1) * page_size,
        limit=page_size,
    )
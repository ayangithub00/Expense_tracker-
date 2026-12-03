from sqlalchemy.orm import Session

from app import models, schemas


# Insert a new expense row into the database.
def create_expense(db: Session, data: schemas.ExpenseCreate):
    expense = models.Expense(**data.model_dump())
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


# Fetch one expense by primary key ID.
def get_expense(db: Session, expense_id: int):
    return db.get(models.Expense, expense_id)


# Apply partial updates to an existing expense and commit.
def update_expense(db: Session, expense: models.Expense, data: schemas.ExpenseUpdate):
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(expense, field, value)
    db.commit()
    db.refresh(expense)
    return expense


# Delete an expense row from the database.
def delete_expense(db: Session, expense: models.Expense):
    db.delete(expense)
    db.commit()
    
# Query expenses with optional filters, newest-first sorting, and pagination.
def list_expenses(
    db: Session,
    start_date=None,
    end_date=None,
    category_id=None,
    offset: int = 0,
    limit: int = 10,
):
    query = db.query(models.Expense)
    if start_date:
        query = query.filter(models.Expense.expense_date >= start_date)
    if end_date:
        query = query.filter(models.Expense.expense_date <= end_date)
    if category_id:
        query = query.filter(models.Expense.category_id == category_id)
    return (
        query.order_by(models.Expense.expense_date.desc(), models.Expense.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
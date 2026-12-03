from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app import models, schemas
from app.crud import categories as crud
from app.database import get_db


router = APIRouter(prefix="/categories", tags=["categories"])

# Create a new category if its name does not already exist.
@router.post("", response_model=schemas.CategoryOut, status_code=201)
def create(data: schemas.CategoryCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Category).filter(models.Category.name == data.name).first()
    if existing:
        raise HTTPException(status_code=409, detail="Category already exists")
    return crud.create_category(db, data)

# Duplicate route kept from earlier setup (shadowed by the route above).
@router.post("", response_model=schemas.CategoryOut , status_code=201)
def create(data : schemas.CategoryCreate , db: Session = Depends(get_db)):
    return crud.create_category(data,db)

# Return all saved categories.
@router.get("", response_model=list[schemas.CategoryOut])
def list_all(db: Session = Depends(get_db)):
    return crud.list_categories(db)

# Delete a category only if it exists and is not used by any expense.
@router.delete("/{category_id}", status_code=204)
def delete(category_id: int, db: Session = Depends(get_db)):
    category = db.get(models.Category, category_id)
    if category is None:
        raise HTTPException(status_code=404, detail="Category not found")

    in_use = db.query(models.Expense).filter(models.Expense.category_id == category_id).first()
    if in_use:
        raise HTTPException(status_code=409, detail="Category in use")

    db.delete(category)
    db.commit()
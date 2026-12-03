from sqlalchemy.orm import Session

from app import models, schemas

def create_category(db: Session, data: schemas.CategoryCreate):
    category = models.Category(**data.model_dump())
    db.add(category)
    db.commit()
    db.refresh(category)
    return category

def list_categories(db: Session):
    return db.query(models.Category).all()


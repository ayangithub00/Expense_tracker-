from sqlalchemy.orm import Session

from app import models, schemas

# Insert a new category row into the database.
def create_category(db: Session, data: schemas.CategoryCreate):
    category = models.Category(**data.model_dump())
    db.add(category)
    db.commit()
    db.refresh(category)
    return category

# Query and return all categories from the database.
def list_categories(db: Session):
    return db.query(models.Category).all()


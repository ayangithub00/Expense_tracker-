from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

class CategoryCreate(BaseModel):
    name:str = Field(min_length=1 , max_length=50)
    
class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id:int 
    name:str

class ExpenseCreate(BaseModel):
    title:str = Field(min_length=1 , max_length=100)
    amount:Decimal = Field(gt = 0 , max_digits=12 , decimal_places=2)
    expense_date:date
    note: Optional[str] = Field(default=None , max_length=500)
    category_id:int 
    
class ExpenseUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=100)
    amount: Optional[Decimal] = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    expense_date: Optional[date] = None
    note: Optional[str] = Field(default=None, max_length=500)
    category_id: Optional[int] = None

class ExpenseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    amount: Decimal
    expense_date: date
    note: Optional[str]
    category_id: int
    created_at: datetime
    
class MonthlySummary(BaseModel):
    month: str
    total: Decimal

class CategorySummary(BaseModel):
    category: str
    total: Decimal
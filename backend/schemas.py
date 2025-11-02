from sqlmodel import SQLModel
from datetime import datetime
from typing import Optional

class ItemCreate(SQLModel):
    name: str
    description: Optional[str] = None
    scheduled_time: datetime 

class ItemRead(SQLModel):
    id: int
    name: str
    description: Optional[str] = None
    scheduled_time: datetime
    created_at: datetime
    status: str

class ItemUpdate(SQLModel):
    name: Optional[str] = None
    description: Optional[str] = None
    scheduled_time: Optional[datetime] = None
    status: Optional[str] = None
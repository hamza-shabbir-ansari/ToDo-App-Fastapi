from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from typing import Optional

class Item(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    name: str
    description: Optional[str] = None
    
    scheduled_time: datetime
    
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
    status: str = Field(default="PENDING")
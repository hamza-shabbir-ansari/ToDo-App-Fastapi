from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from sqlmodel import Session, select
from typing import List, Optional
from .schemas import ItemCreate, ItemRead, ItemUpdate
from .models import Item
from .database import get_session
from .tasks import process_and_list_item
from datetime import datetime, timedelta, timezone

app = FastAPI(
    title="🚀 API TODO APP",
    description="AI Task Scheduler",
    version="1.0.0"
)


@app.get("/", tags=["Status"])
def read_root():
    return {"status": "AI Reminder API is running!", "version": app.version}

@app.get("/docs", tags=["Status"])
def get_docs():
    return {"message": "Go to /docs to see the Swagger UI."}

# 1 CREATE ENDPOINT 
@app.post("/items/", response_model=ItemRead, tags=["Items & Alarm"])
def create_item(*, session: Session = Depends(get_session), item: ItemCreate, background_tasks: BackgroundTasks):

    current_utc_aware = datetime.now(timezone.utc)
    
    if item.scheduled_time < current_utc_aware + timedelta(seconds=5):
         raise HTTPException(status_code=400, detail="Scheduled time must be at least 5 seconds in the future.")

    # 1 Create the item in PENDING status
    db_item = Item.model_validate(item)
    db_item.status = "PENDING"
    
    session.add(db_item)
    session.commit()
    session.refresh(db_item)

    background_tasks.add_task(process_and_list_item, db_item.id)
    
    return db_item

# 2 READ ENDPOINTS

@app.get("/items/", response_model=List[ItemRead], tags=["Items & Alarm"])
def read_items(
    *, 
    session: Session = Depends(get_session),
    status: Optional[str] = None,
    name: Optional[str] = None
):
    """View all items with optional filtering and searching."""
    query = select(Item)
    
    # 1 Status Filter
    if status:
        query = query.where(Item.status == status.upper())
        
    # 2 Name Search
    if name:
        query = query.where(Item.name.like(f"%{name}%")) 

    items = session.exec(query).all()
    return items


@app.get("/items/{item_id}", response_model=ItemRead, tags=["Items & Alarm"])
def read_item_by_id(*, session: Session = Depends(get_session), item_id: int):
    """Get a single item by its ID."""
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

# 3 UPDATE & DELETE ENDPOINTS

@app.put("/items/{item_id}", response_model=ItemRead, tags=["Items & Alarm"])
def update_item(*, session: Session = Depends(get_session), item_id: int, item: ItemUpdate):
    """Update an existing item."""
    db_item = session.get(Item, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")

    # Update fields from the Pydantic model
    item_data = item.model_dump(exclude_unset=True) 
    db_item.sqlmodel_update(item_data)
    
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item

@app.delete("/items/{item_id}", tags=["Items & Alarm"])
def delete_item(*, session: Session = Depends(get_session), item_id: int):
    """Delete an item and cancel any pending alarm/listing."""
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    session.delete(item)
    session.commit()
    return {"ok": True}
import time
from datetime import datetime
from sqlmodel import Session, select
from .database import engine
from .models import Item

def process_and_list_item(item_id: int):
    """
    This function simulates the waiting and then updates the item status.
    NOTE: For real-world long delays, a proper Task Queue (Celery/Redis)
    is needed, not FastAPI's simple BackgroundTasks.
    We are using a simplified approach here.
    """
    
    with Session(engine) as session:
        item = session.get(Item, item_id)
        if not item:
            print(f"Error: Item {item_id} not found for listing.")
            return

        wait_time = (item.scheduled_time - datetime.utcnow()).total_seconds()
        
        if wait_time > 0:
            print(f"Item {item_id} scheduled. Waiting for {wait_time:.2f} seconds...")

            time.sleep(wait_time) 
        
        item.status = "LISTED"
        session.add(item)
        session.commit()
        session.refresh(item)
        print(f"Item {item_id} status updated to LISTED (ALARM!).")
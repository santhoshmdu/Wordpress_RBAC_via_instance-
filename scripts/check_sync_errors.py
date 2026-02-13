from app.database import SessionLocal
from app.models import ContentSync, SyncStatus
from sqlalchemy import desc

db = SessionLocal()
syncs = db.query(ContentSync).order_by(desc(ContentSync.synced_at)).limit(10).all()

print(f"Checking last 10 sync attempts:")
for s in syncs:
    print(f"[{s.synced_at}] Content: {s.content_id} - Status: {s.sync_status} - Error: {s.error_message}")

db.close()

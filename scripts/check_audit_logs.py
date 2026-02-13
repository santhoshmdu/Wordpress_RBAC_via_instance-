from app.database import SessionLocal
from app.models import AuditLog
from sqlalchemy import desc

db = SessionLocal()
logs = db.query(AuditLog).order_by(desc(AuditLog.created_at)).limit(20).all()

print(f"Checking last 20 audit logs:")
for log in logs:
    print(f"[{log.created_at}] {log.event_type} - Actor: {log.actor_user_id} - Metadata: {log.metadata_info}")

db.close()

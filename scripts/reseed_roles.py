import sys
import os

# Add backend directory to path to allow imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../wp_rbac/backend')))

from app.services.init_service import init_db_data
from app.database import SessionLocal

print("Reseeding Roles and Privileges...")
db = SessionLocal()
try:
    init_db_data(db)
    print("✅ Successfully reseeded roles and privileges.")
except Exception as e:
    print(f"❌ Error reseeding: {e}")
finally:
    db.close()

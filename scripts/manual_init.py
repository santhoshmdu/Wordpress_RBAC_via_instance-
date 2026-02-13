from app.services.init_service import init_db_data
import sys

try:
    print("Running init_db_data manually...")
    init_db_data()
    print("Success.")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

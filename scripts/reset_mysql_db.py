from app.core.config import settings
import pymysql
import sys

def reset_db():
    print("Resetting MySQL Database...")
    db_config = settings.DB_CONNECTION_DETAILS
    
    try:
        conn = pymysql.connect(
            host=db_config["host"],
            user=db_config["user"],
            password=db_config["password"],
            port=db_config["port"],
            charset='utf8mb4'
        )
        with conn.cursor() as cursor:
            # Drop the main DB and recreate
            cursor.execute("DROP DATABASE IF EXISTS rbac_db")
            cursor.execute("CREATE DATABASE rbac_db")
            print("Database rbac_db recreated.")
            
            # Also look for user dbs and clean them if needed? 
            # For now just cleaning main DB to fix schema mismatch.
            
        conn.commit()
        conn.close()
        print("Success.")
    except Exception as e:
        print(f"Failed: {e}")

if __name__ == "__main__":
    reset_db()

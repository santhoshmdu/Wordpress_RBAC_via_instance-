from app.core.config import settings
import pymysql

def inspect_schema():
    print("Connecting to DB...")
    db_config = settings.DB_CONNECTION_DETAILS
    
    try:
        conn = pymysql.connect(
            host=db_config["host"],
            user=db_config["user"],
            password=db_config["password"],
            port=db_config["port"],
            database=db_config["database"],
            charset='utf8mb4'
        )
    except Exception as e:
        print(f"Error connecting: {e}")
        return

    print(f"\n=== Database Structure: {db_config['database']} ===\n")
    
    with conn.cursor() as cursor:
        # Get all tables
        cursor.execute("SHOW TABLES")
        tables = [row[0] for row in cursor.fetchall()]
        
        for table in tables:
            print(f"Table: {table}")
            print("-" * 50)
            
            # Columns
            cursor.execute(f"DESCRIBE `{table}`")
            columns = cursor.fetchall()
            print(f"{'Field':<25} | {'Type':<20} | {'Null':<5} | {'Key':<5} | {'Default'}")
            for col in columns:
                # Field, Type, Null, Key, Default, Extra
                print(f"{col[0]:<25} | {col[1]:<20} | {col[2]:<5} | {col[3]:<5} | {col[4]}")
            
            # Foreign Keys (Constraint lookup)
            cursor.execute(f"""
                SELECT 
                    COLUMN_NAME, 
                    REFERENCED_TABLE_NAME, 
                    REFERENCED_COLUMN_NAME 
                FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE 
                WHERE 
                    TABLE_SCHEMA = '{db_config['database']}' AND 
                    TABLE_NAME = '{table}' AND 
                    REFERENCED_TABLE_NAME IS NOT NULL
            """)
            fks = cursor.fetchall()
            if fks:
                print("\nForeign Keys:")
                for fk in fks:
                    print(f"  {fk[0]} -> {fk[1]}.{fk[2]}")
            
            print("\n")
            
    conn.close()

if __name__ == "__main__":
    inspect_schema()

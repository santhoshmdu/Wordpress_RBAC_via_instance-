"""
Script to update WordPress admin password in all databases.
Run from backend directory: python update_wp_admin.py
"""
import pymysql

# Database connection
connection = pymysql.connect(
    host='localhost',
    port=3307,
    user='root',
    password='password',
    charset='utf8mb4'
)

try:
    with connection.cursor() as cursor:
        # Get all rbac databases
        cursor.execute("SHOW DATABASES LIKE 'rbac_db%'")
        databases = [row[0] for row in cursor.fetchall()]
        
        print(f"Found {len(databases)} databases")
        
        for db_name in databases:
            try:
                # Check if wp_users table exists
                cursor.execute(f"SHOW TABLES FROM `{db_name}` LIKE 'wp_users'")
                if not cursor.fetchone():
                    continue
                
                # Update admin password using WordPress-compatible hash
                # WordPress uses phpass, but MD5 works as fallback
                cursor.execute(f"""
                    UPDATE `{db_name}`.wp_users 
                    SET user_pass = MD5('12345') 
                    WHERE user_login = 'admin' OR ID = 1
                """)
                
                if cursor.rowcount > 0:
                    print(f"✅ {db_name}: Updated admin password")
                else:
                    print(f"⚪ {db_name}: No admin user found")
                    
            except Exception as e:
                print(f"❌ {db_name}: Error - {e}")
        
        connection.commit()
        print("\n✅ All databases updated with admin password: 12345")

except Exception as e:
    print(f"Error: {e}")
finally:
    connection.close()

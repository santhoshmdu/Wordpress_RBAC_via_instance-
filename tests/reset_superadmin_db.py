import pymysql

# Config matches docker-compose mapping
DB_CONFIG = {
    'host': 'localhost',
    'port': 3307,
    'user': 'root',
    'password': 'password',
    'charset': 'utf8mb4'
}

def reset_db(db_name):
    print(f"Connecting to DB to drop {db_name}...")
    try:
        conn = pymysql.connect(**DB_CONFIG)
        with conn.cursor() as cursor:
            cursor.execute(f"DROP DATABASE IF EXISTS `{db_name}`")
        conn.commit()
        conn.close()
        print(f"✅ Successfully dropped {db_name}")
    except Exception as e:
        print(f"❌ Failed to drop {db_name}: {e}")

if __name__ == "__main__":
    reset_db("rbac_db_u-superadmin")

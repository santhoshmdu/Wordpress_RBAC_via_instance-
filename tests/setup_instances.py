"""
Setup script to properly initialize all instance databases:
1. main-test instance
2. superadmin instance
3. Verify deltas table exists
"""
import pymysql
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_HOST = "localhost"
DB_PORT = 3307
DB_USER = "root"
DB_PASSWORD = "password"
SOURCE_DB = "rbac_db"

def create_instance_db(db_name, target_url):
    """Create and seed an instance database"""
    logger.info(f"Setting up {db_name} with URL {target_url}")
    
    try:
        connection = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        with connection:
            with connection.cursor() as cursor:
                # Create database
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
                
                # Check if tables exist
                cursor.execute(f"SHOW TABLES FROM `{db_name}` LIKE 'wp_%'")
                existing_tables = cursor.fetchall()
                
                if existing_tables:
                    logger.info(f"  {db_name} already has {len(existing_tables)} tables, skipping clone")
                else:
                    # Clone from source
                    cursor.execute("SET SESSION sql_mode = ''")
                    cursor.execute("SET FOREIGN_KEY_CHECKS=0")
                    
                    # Get wp_ tables from source
                    cursor.execute(f"SHOW TABLES FROM `{SOURCE_DB}` LIKE 'wp_%'")
                    rows = cursor.fetchall()
                    tables = [list(row.values())[0] for row in rows]
                    
                    for table in tables:
                        try:
                            cursor.execute(f"DROP TABLE IF EXISTS `{db_name}`.`{table}`")
                            cursor.execute(f"CREATE TABLE `{db_name}`.`{table}` LIKE `{SOURCE_DB}`.`{table}`")
                            cursor.execute(f"INSERT INTO `{db_name}`.`{table}` SELECT * FROM `{SOURCE_DB}`.`{table}`")
                            logger.info(f"  Cloned {table}")
                        except Exception as e:
                            logger.error(f"  Failed to clone {table}: {e}")
                    
                    cursor.execute("SET FOREIGN_KEY_CHECKS=1")
                
                # Update URLs
                cursor.execute(f"UPDATE `{db_name}`.wp_options SET option_value=%s WHERE option_name='siteurl'", (target_url,))
                cursor.execute(f"UPDATE `{db_name}`.wp_options SET option_value=%s WHERE option_name='home'", (target_url,))
                
                # Enable RBAC
                cursor.execute(f"INSERT INTO `{db_name}`.wp_options (option_name, option_value, autoload) VALUES ('wp_rbac_enabled', '1', 'yes') ON DUPLICATE KEY UPDATE option_value='1'")
                cursor.execute(f"INSERT INTO `{db_name}`.wp_options (option_name, option_value, autoload) VALUES ('wp_rbac_fastapi_url', 'http://backend:8000', 'yes') ON DUPLICATE KEY UPDATE option_value='http://backend:8000'")
            
            connection.commit()
        
        logger.info(f"✅ {db_name} setup complete")
        return True
    except Exception as e:
        logger.error(f"❌ Failed to setup {db_name}: {e}")
        return False


def verify_main_db():
    """Verify the main rbac_db has deltas table"""
    try:
        connection = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=SOURCE_DB,
            charset='utf8mb4'
        )
        with connection:
            with connection.cursor() as cursor:
                cursor.execute("SHOW TABLES LIKE 'deltas'")
                if cursor.fetchone():
                    logger.info("✅ deltas table exists in rbac_db")
                else:
                    logger.info("❌ deltas table NOT found in rbac_db")
                
                # Check instances table
                cursor.execute("SHOW TABLES LIKE 'instances'")
                if cursor.fetchone():
                    logger.info("✅ instances table exists")
                    
                    # Show instances
                    cursor.execute("SELECT id, instance_type, owner_user_id FROM instances")
                    instances = cursor.fetchall()
                    logger.info(f"   Instances: {instances}")
                else:
                    logger.info("❌ instances table NOT found")
        return True
    except Exception as e:
        logger.error(f"Error: {e}")
        return False


def main():
    print("=" * 60)
    print("Instance Database Setup")
    print("=" * 60)
    
    # 1. Verify main DB
    print("\n1. Checking main database...")
    verify_main_db()
    
    # 2. Setup main-test
    print("\n2. Setting up main-test instance...")
    create_instance_db("rbac_db_main_test", "http://localhost:8081/main-test")
    
    # 3. Setup superadmin instances
    print("\n3. Setting up superadmin instances...")
    create_instance_db("rbac_db_u-superadmin", "http://localhost:8081/superadmin")
    create_instance_db("rbac_db_superadmin", "http://localhost:8081/superadmin")
    
    # 4. List all databases
    print("\n4. Final database list:")
    try:
        connection = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            charset='utf8mb4'
        )
        with connection:
            with connection.cursor() as cursor:
                cursor.execute("SHOW DATABASES LIKE 'rbac_db%'")
                dbs = cursor.fetchall()
                for db in dbs:
                    db_name = list(db.values())[0]
                    cursor.execute(f"SELECT COUNT(*) as cnt FROM `{db_name}`.wp_posts WHERE post_status='publish'")
                    result = cursor.fetchone()
                    count = result['cnt'] if result else 0
                    print(f"   {db_name}: {count} published posts")
    except Exception as e:
        print(f"   Error: {e}")
    
    print("\n" + "=" * 60)
    print("Setup Complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()

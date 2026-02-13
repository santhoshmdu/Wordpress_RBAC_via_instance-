from app.core.config import settings
import pymysql

def mock_wp_tables():
    print("Mocking WP Tables in rbac_db...")
    db_config = settings.DB_CONNECTION_DETAILS
    conn = pymysql.connect(
        host=db_config["host"],
        user=db_config["user"],
        password=db_config["password"],
        port=db_config["port"],
        charset='utf8mb4',
        autocommit=True
    )
    
    with conn.cursor() as cursor:
        cursor.execute("USE rbac_db")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS wp_posts (
                ID bigint(20) unsigned NOT NULL AUTO_INCREMENT,
                post_author bigint(20) unsigned NOT NULL DEFAULT '0',
                post_date datetime NOT NULL,
                post_date_gmt datetime NOT NULL,
                post_content longtext COLLATE utf8mb4_unicode_ci NOT NULL,
                post_title text COLLATE utf8mb4_unicode_ci NOT NULL,
                post_excerpt text COLLATE utf8mb4_unicode_ci NOT NULL,
                post_status varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'publish',
                comment_status varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'open',
                ping_status varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'open',
                post_password varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
                post_name varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
                to_ping text COLLATE utf8mb4_unicode_ci NOT NULL,
                pinged text COLLATE utf8mb4_unicode_ci NOT NULL,
                post_modified datetime NOT NULL,
                post_modified_gmt datetime NOT NULL,
                post_content_filtered longtext COLLATE utf8mb4_unicode_ci NOT NULL,
                post_parent bigint(20) unsigned NOT NULL DEFAULT '0',
                guid varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
                menu_order int(11) NOT NULL DEFAULT '0',
                post_type varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'post',
                post_mime_type varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
                comment_count bigint(20) NOT NULL DEFAULT '0',
                PRIMARY KEY (ID),
                KEY post_name (post_name(191)),
                KEY type_status_date (post_type,post_status,post_date,ID),
                KEY post_parent (post_parent),
                KEY post_author (post_author)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """)

        # Create wp_postmeta
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS wp_postmeta (
                meta_id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
                post_id bigint(20) unsigned NOT NULL DEFAULT '0',
                meta_key varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
                meta_value longtext COLLATE utf8mb4_unicode_ci,
                PRIMARY KEY (meta_id),
                KEY post_id (post_id),
                KEY meta_key (meta_key(191))
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """)

        # Seed essential options
        cursor.execute("""
            INSERT IGNORE INTO wp_options (option_name, option_value, autoload) VALUES 
            ('siteurl', 'http://localhost:8080', 'yes'),
            ('home', 'http://localhost:8080', 'yes'),
            ('blogname', 'RBAC Main', 'yes');
        """)

        # Seed a sample post
        cursor.execute("""
            INSERT IGNORE INTO wp_posts (ID, post_author, post_date, post_date_gmt, post_content, post_title, post_excerpt, post_status, post_modified, post_modified_gmt, post_name, to_ping, pinged, post_content_filtered)
            VALUES (1, 1, NOW(), NOW(), 'Hello World Content', 'Hello World', '', 'publish', NOW(), NOW(), 'hello-world', '', '', '');
        """)
        
        # Seed sample meta
        cursor.execute("""
            INSERT IGNORE INTO wp_postmeta (post_id, meta_key, meta_value)
            VALUES (1, '_rbac_sync_test', 'working');
        """)
    conn.close()
    print("Done.")

if __name__ == "__main__":
    mock_wp_tables()

from sqlalchemy import create_engine, text

SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:@localhost/wp_rbac"
engine = create_engine(SQLALCHEMY_DATABASE_URL)

with engine.connect() as conn:
    print("Updating content_items.current_state ENUM...")
    try:
        # We must re-declare ALL values in the ENUM
        conn.execute(text("ALTER TABLE content_items MODIFY COLUMN current_state ENUM('DRAFT', 'REVIEW', 'APPROVED', 'READY_FOR_DEPLOY', 'PUBLISHED', 'ARCHIVED') DEFAULT 'DRAFT'"))
        conn.commit()
        print("Success!")
    except Exception as e:
        print(f"Error: {e}")

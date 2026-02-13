from app.database import engine
from sqlalchemy import text

def reset_content_tables():
    with engine.connect() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        conn.execute(text("DROP TABLE IF EXISTS content_approvals"))
        conn.execute(text("DROP TABLE IF EXISTS content_items"))
        conn.execute(text("DROP TABLE IF EXISTS snapshots"))
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        conn.commit()
    print("Content tables dropped.")

if __name__ == "__main__":
    reset_content_tables()

from app import models, database

def list_users():
    db = database.SessionLocal()
    users = db.query(models.User).all()
    print(f"Total Users: {len(users)}")
    for u in users:
        print(f"ID: {u.id} | Email: {u.email} | Status: {u.status}")
    db.close()

if __name__ == "__main__":
    list_users()

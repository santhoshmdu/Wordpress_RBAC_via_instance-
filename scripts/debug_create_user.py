from app.database import SessionLocal, engine
from app import models, schemas, crud
from app.api import users
from fastapi import HTTPException

# Ensure tables
models.Base.metadata.create_all(bind=engine)

db = SessionLocal()

print("Checking Security Policy table...")
try:
    policy = db.query(models.SecurityPolicy).first()
    print(f"Policy found: {policy}")
except Exception as e:
    print(f"Policy check failed: {e}")

print("Attempting to create user via CRUD directly...")
try:
    user_in = schemas.UserCreate(
        email="debug_crud_user@example.com",
        password="Password123!",
        display_name="Debug User",
        roles=["ROLE_EDITOR"]
    )
    user = crud.create_user(db, user_in)
    print(f"User created: {user.id}")
    
    # Clean up
    db.delete(user)
    db.commit()
    print("User deleted.")
except Exception as e:
    print(f"Create FAILED: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()

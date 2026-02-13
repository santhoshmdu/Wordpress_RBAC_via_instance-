from app.database import SessionLocal
from app import models, crud
from app.core.rbac import get_user_privileges

db = SessionLocal()
try:
    user = crud.get_user_by_email(db, "super@example.com")
    if user:
        print(f"User: {user.email}")
        print(f"Roles: {[r.name for r in user.roles]}")
        privs = get_user_privileges(user)
        print(f"Privileges: {privs}")
        if "USER_CREATE" in privs:
            print("Has USER_CREATE")
        else:
            print("MISSING USER_CREATE")
    else:
        print("Super user not found!")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()

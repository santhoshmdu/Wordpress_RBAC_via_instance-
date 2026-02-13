from app import models, database, utils
from sqlalchemy import text

def debug():
    db = database.SessionLocal()
    try:
        # 1. Check Schema (MFA column)
        try:
            db.execute(text("SELECT mfa_secret FROM users LIMIT 1"))
            print("✅ 'mfa_secret' column exists.")
        except Exception as e:
            print(f"❌ 'mfa_secret' column query failed: {e}")
            return

        # 2. Get Admin User
        user = db.query(models.User).filter(models.User.email == "admin@company.com").first()
        if not user:
            print("❌ User 'admin@company.com' NOT found.")
            # Print all users
            all_users = db.query(models.User).all()
            print(f"Found {len(all_users)} users: {[u.email for u in all_users]}")
            return
        
        print(f"✅ User found: {user.email}")
        print(f"   Hash: {user.hashed_password}")
        print(f"   MFA Secret: {user.mfa_secret}")

        # 3. Test Password
        password = "password123"
        is_valid = utils.verify_password(password, user.hashed_password)
        print(f"✅ Password '{password}' is valid: {is_valid}")
        
        if not is_valid:
            print("   (Trying re-hash comparison...)")
            new_hash = utils.get_password_hash(password)
            print(f"   New Hash of '{password}': {new_hash}")

    finally:
        db.close()

if __name__ == "__main__":
    debug()

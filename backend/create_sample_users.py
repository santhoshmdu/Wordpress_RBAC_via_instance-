import sys
import os
import uuid

# Ensure backend package is in path
sys.path.append(os.getcwd())

from app.database import SessionLocal, engine
from app import models
from app.utils import get_password_hash

def create_users():
    db = SessionLocal()
    try:
        # Define users to create
        users_data = [
            {"username": "Super Admin", "email": "super@example.com", "password": "SuperPass123!", "role": "ROLE_SUPER_ADMIN"},
            {"username": "Admin User", "email": "admin@example.com", "password": "AdminPass123!", "role": "ROLE_ADMINISTRATOR"},
            {"username": "Editor User", "email": "editor@example.com", "password": "EditorPass123!", "role": "ROLE_EDITOR"},
            {"username": "Viewer User", "email": "viewer@example.com", "password": "ViewerPass123!", "role": "ROLE_VIEWER"}
        ]
        
        credentials_file = "C:\\xampp\\htdocs\\RBAC\\credentials.txt"
        with open(credentials_file, "w") as f:
            f.write("RBAC SAMPLE CREDENTIALS\n")
            f.write("=======================\n\n")

            for user_data in users_data:
                # Check if role exists
                role = db.query(models.Role).filter(models.Role.id == user_data["role"]).first()
                if not role:
                    print(f"Warning: Role {user_data['role']} not found. Creating it...")
                    role = models.Role(id=user_data["role"], name=user_data["role"].replace('ROLE_', '').title(), description=f"Sample {user_data['role']}")
                    db.add(role)
                    db.commit()

                # Check if user exists
                user = db.query(models.User).filter(models.User.email == user_data["email"]).first()
                if not user:
                    user_id = f"u-{uuid.uuid4().hex[:8]}"
                    new_user = models.User(
                        id=user_id,
                        email=user_data["email"],
                        display_name=user_data["username"],
                        hashed_password=get_password_hash(user_data["password"]),
                        status="ACTIVE"
                    )
                    new_user.roles.append(role)
                    db.add(new_user)
                    db.commit()
                    print(f"Created user: {user_data['email']}")
                else:
                    print(f"User {user_data['email']} already exists. Updating password...")
                    user.hashed_password = get_password_hash(user_data["password"])
                    # Ensure role
                    user_role_ids = [r.id for r in user.roles]
                    if role.id not in user_role_ids:
                        user.roles.append(role)
                    db.commit()

                f.write(f"Role: {user_data['role']}\n")
                f.write(f"Email: {user_data['email']}\n")
                f.write(f"Password: {user_data['password']}\n")
                f.write("-----------------------\n")
        
        print(f"Credentials saved to {credentials_file}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_users()


import sys
import os
from sqlalchemy.orm import Session
from passlib.context import CryptContext

# Add backend directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../wp_rbac/backend')))

from app import models, database

# Match app/utils.py scheme
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

def get_password_hash(password):
    return pwd_context.hash(password)

def seed_users():
    db = database.SessionLocal()
    
    users_to_sync = [
        # Original
        {"email": "super@example.com", "password": "SuperPass123!", "role": "ROLE_SUPER_ADMIN", "name": "Super Admin"},
        {"email": "admin@example.com", "password": "AdminPass123!", "role": "ROLE_ADMINISTRATOR", "name": "Administrator"},
        {"email": "editor@example.com", "password": "EditorPass123!", "role": "ROLE_EDITOR", "name": "Editor"},
        {"email": "viewer@example.com", "password": "ViewerPass123!", "role": "ROLE_VIEWER", "name": "Viewer"},
        # New
        {"email": "author@example.com", "password": "AuthorPass123!", "role": "ROLE_AUTHOR", "name": "Author"},
        {"email": "contributor@example.com", "password": "ContributorPass123!", "role": "ROLE_CONTRIBUTOR", "name": "Contributor"},
        {"email": "subscriber@example.com", "password": "SubscriberPass123!", "role": "ROLE_SUBSCRIBER", "name": "Subscriber"},
    ]
    
    print("Seeding/Updating users...")
    
    for u in users_to_sync:
        user = db.query(models.User).filter(models.User.email == u["email"]).first()
        hashed = get_password_hash(u["password"])
        
        if not user:
            print(f"Creating {u['email']}...")
            user = models.User(
                id=f"user-{u['role'].lower().replace('role_', '')}", # Deterministic ID
                email=u["email"],
                hashed_password=hashed,
                display_name=u["name"],
                status="ACTIVE"
            )
            db.add(user)
        else:
            print(f"Updating {u['email']}...")
            user.hashed_password = hashed
            user.display_name = u["name"]
            user.status = "ACTIVE"
        
        # Ensure role
        role_obj = db.query(models.Role).filter(models.Role.id == u["role"]).first()
        if role_obj:
            if role_obj not in user.roles:
                user.roles.append(role_obj)
        else:
            print(f"Warning: Role {u['role']} not found!")
            
    db.commit()
    db.close()
    print("✅ Users seeded and updated.")

if __name__ == "__main__":
    seed_users()

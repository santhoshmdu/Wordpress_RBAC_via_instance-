"""
Script to reset users and create fresh ones with specific roles.
Run from backend directory: python reset_users.py
"""
import sys
sys.path.insert(0, '.')

from sqlalchemy.orm import Session
from sqlalchemy import text
from app.database import SessionLocal
from app.models import User, Role
from app import utils
import logging
import uuid

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# User definitions - matching credentials.txt
USERS = [
    {
        "email": "super@example.com",
        "password": "SuperPass123!",
        "display_name": "Super Admin",
        "role_id": "ROLE_SUPER_ADMIN"
    },
    {
        "email": "admin@example.com",
        "password": "AdminPass123!",
        "display_name": "Administrator",
        "role_id": "ROLE_ADMINISTRATOR"
    },
    {
        "email": "editor@example.com",
        "password": "EditorPass123!",
        "display_name": "Content Editor",
        "role_id": "ROLE_EDITOR"
    },
    {
        "email": "author@example.com",
        "password": "AuthorPass123!",
        "display_name": "Content Author",
        "role_id": "ROLE_AUTHOR"
    },
    {
        "email": "contributor@example.com",
        "password": "ContributorPass123!",
        "display_name": "Content Contributor",
        "role_id": "ROLE_CONTRIBUTOR"
    },
    {
        "email": "subscriber@example.com",
        "password": "SubscriberPass123!",
        "display_name": "Subscriber",
        "role_id": "ROLE_SUBSCRIBER"
    },
    {
        "email": "viewer@example.com",
        "password": "ViewerPass123!",
        "display_name": "Viewer",
        "role_id": "ROLE_VIEWER"
    },
]

def reset_and_create_users():
    db = SessionLocal()
    
    try:
        # 1. Disable FK checks and delete all users
        logger.info("Cleaning up existing users...")
        db.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        
        # Delete user_roles associations first
        db.execute(text("DELETE FROM user_roles"))
        
        # Delete instances (they reference users)
        db.execute(text("DELETE FROM instances"))
        
        # Delete users
        deleted = db.execute(text("DELETE FROM users"))
        db.commit()
        logger.info(f"Deleted existing users and associations")
        
        # Re-enable FK checks
        db.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        db.commit()
        
        # 2. Create new users with roles
        created_users = []
        
        for user_data in USERS:
            # Check if role exists
            role = db.query(Role).filter(Role.id == user_data["role_id"]).first()
            
            if not role:
                logger.warning(f"Role {user_data['role_id']} not found, skipping user {user_data['email']}")
                continue
            
            # Generate user ID
            user_id = f"u-{user_data['email'].split('@')[0]}"
            
            # Hash password
            hashed_password = utils.get_password_hash(user_data["password"])
            
            # Create user
            user = User(
                id=user_id,
                email=user_data["email"],
                display_name=user_data["display_name"],
                hashed_password=hashed_password,
                status="ACTIVE"
            )
            
            # Assign role
            user.roles.append(role)
            
            db.add(user)
            created_users.append({
                "id": user_id,
                "email": user_data["email"],
                "display_name": user_data["display_name"],
                "role": user_data["role_id"],
                "password": user_data["password"]
            })
            
            logger.info(f"Created user: {user_data['email']} ({user_data['role_id']})")
        
        db.commit()
        
        # 3. Print summary
        logger.info("\n" + "="*60)
        logger.info("USER CREATION COMPLETE")
        logger.info("="*60)
        
        print("\nCreated Users:")
        print("-" * 60)
        for u in created_users:
            print(f"  Email: {u['email']}")
            print(f"  Password: {u['password']}")
            print(f"  Role: {u['role']}")
            print(f"  ID: {u['id']}")
            print("-" * 60)
        
        return created_users
        
    except Exception as e:
        logger.error(f"Error: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    reset_and_create_users()
    print("\nNow run: python reset_instances.py")
    print("To create WordPress instances for all users")

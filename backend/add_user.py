"""
Script to add a single user.
Run from backend directory: python add_user.py
"""
import sys
sys.path.insert(0, '.')

from app.database import SessionLocal
from app.models import User, Role
from app import utils
from app.services.workspace_service import create_workspace_db
from app.models import Instance, InstanceType, InstanceStatus

db = SessionLocal()

# User details
email = "admin@company.com"
password = "password123"
display_name = "Company Admin"
role_id = "ROLE_SUPER_ADMIN"

try:
    # Check if user already exists
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        print(f"User {email} already exists, deleting...")
        db.delete(existing)
        db.commit()
    
    # Get role
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        print(f"Role {role_id} not found!")
        exit(1)
    
    # Create user
    user_id = "u-company-admin"
    hashed_password = utils.get_password_hash(password)
    
    user = User(
        id=user_id,
        email=email,
        display_name=display_name,
        hashed_password=hashed_password,
        status="ACTIVE"
    )
    user.roles.append(role)
    
    db.add(user)
    db.commit()
    
    print(f"Created user: {email}")
    print(f"  ID: {user_id}")
    print(f"  Role: {role_id}")
    print(f"  Password: {password}")
    
    # Create WordPress instance
    safe_user_id = user_id.replace('-', '_')
    db_name = f"rbac_db_{safe_user_id}"
    base_url = f"http://localhost:8081/{user_id}/"
    
    print(f"\nCreating WordPress instance...")
    try:
        create_workspace_db(db_name, base_url.rstrip('/'))
        print(f"  Database: {db_name}")
    except Exception as e:
        print(f"  Database warning: {e}")
    
    # Check if instance exists
    existing_inst = db.query(Instance).filter(Instance.id == user_id).first()
    if existing_inst:
        db.delete(existing_inst)
        db.commit()
    
    # Create instance record
    instance = Instance(
        id=user_id,
        instance_type=InstanceType.USER_WORKSPACE,
        owner_user_id=user_id,
        base_url=base_url,
        wp_database=db_name,
        status=InstanceStatus.ACTIVE
    )
    db.add(instance)
    db.commit()
    
    print(f"  URL: {base_url}")
    print(f"\n✅ User {email} created successfully!")

except Exception as e:
    print(f"Error: {e}")
    db.rollback()
finally:
    db.close()

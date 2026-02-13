"""
Script to verify and fix role-privilege mappings.
Run from backend directory: python verify_privileges.py
"""
import sys
sys.path.insert(0, '.')

from app.database import SessionLocal
from app.models import Role, Privilege

db = SessionLocal()

# WordPress-standard role privilege mappings
ROLE_PRIVILEGES = {
    "ROLE_SUPER_ADMIN": [
        # All privileges - elevated admin has everything
        "ELEVATED_ADMIN",
        "USER_READ", "USER_CREATE", "USER_EDIT", "USER_DELETE",
        "ROLE_READ", "ROLE_CREATE", "ROLE_EDIT", "ROLE_DELETE",
        "POST_READ", "POST_CREATE", "POST_EDIT", "POST_DELETE", "POST_PUBLISH",
        "MEDIA_READ", "MEDIA_UPLOAD", "MEDIA_DELETE",
        "COMMENT_READ", "COMMENT_MODERATE", "COMMENT_DELETE",
        "CONTENT_APPROVE", "CONTENT_PUBLISH", "CONTENT_DEPLOY",
        "SETTINGS_READ", "SETTINGS_EDIT",
        "SECURITY_READ", "SECURITY_EDIT",
    ],
    "ROLE_ADMINISTRATOR": [
        "USER_READ", "USER_CREATE", "USER_EDIT",
        "ROLE_READ",
        "POST_READ", "POST_CREATE", "POST_EDIT", "POST_DELETE", "POST_PUBLISH",
        "MEDIA_READ", "MEDIA_UPLOAD", "MEDIA_DELETE",
        "COMMENT_READ", "COMMENT_MODERATE", "COMMENT_DELETE",
        "CONTENT_APPROVE", "CONTENT_PUBLISH",
        "SETTINGS_READ", "SETTINGS_EDIT",
    ],
    "ROLE_EDITOR": [
        "POST_READ", "POST_CREATE", "POST_EDIT", "POST_DELETE", "POST_PUBLISH",
        "MEDIA_READ", "MEDIA_UPLOAD",
        "COMMENT_READ", "COMMENT_MODERATE",
        "CONTENT_APPROVE",
    ],
    "ROLE_AUTHOR": [
        "POST_READ", "POST_CREATE", "POST_EDIT", "POST_PUBLISH",
        "MEDIA_READ", "MEDIA_UPLOAD",
    ],
    "ROLE_CONTRIBUTOR": [
        "POST_READ", "POST_CREATE", "POST_EDIT",
        "MEDIA_READ",
    ],
    "ROLE_SUBSCRIBER": [
        "POST_READ",
        "COMMENT_READ",
    ],
    "ROLE_VIEWER": [
        "POST_READ",
        "MEDIA_READ",
        "COMMENT_READ",
    ],
}

try:
    # Get all existing privileges
    all_privileges = {p.code: p for p in db.query(Privilege).all()}
    print(f"Found {len(all_privileges)} privileges in database")
    
    # Create any missing privileges
    missing_privs = set()
    for role_id, priv_codes in ROLE_PRIVILEGES.items():
        for code in priv_codes:
            if code not in all_privileges:
                missing_privs.add(code)
    
    if missing_privs:
        print(f"\nCreating {len(missing_privs)} missing privileges...")
        for code in missing_privs:
            parts = code.split('_')
            resource = parts[0] if len(parts) > 1 else code
            action = parts[1] if len(parts) > 1 else "OTHER"
            
            priv = Privilege(
                code=code,
                resource=resource,
                action=action,
                description=f"{action.title()} {resource.lower()}"
            )
            db.add(priv)
            all_privileges[code] = priv
            print(f"  Created: {code}")
        db.commit()
    
    # Update role privilege assignments
    print("\n" + "="*60)
    print("ROLE-PRIVILEGE MAPPINGS")
    print("="*60)
    
    for role_id, priv_codes in ROLE_PRIVILEGES.items():
        role = db.query(Role).filter(Role.id == role_id).first()
        if not role:
            print(f"\n❌ Role {role_id} not found!")
            continue
        
        # Clear existing privileges
        role.privileges = []
        
        # Add new privileges
        assigned = []
        for code in priv_codes:
            if code in all_privileges:
                role.privileges.append(all_privileges[code])
                assigned.append(code)
        
        print(f"\n{role.name} ({role_id}):")
        print(f"  Privileges ({len(assigned)}): {', '.join(sorted(assigned))}")
    
    db.commit()
    
    print("\n" + "="*60)
    print("✅ All role-privilege mappings updated successfully!")
    print("="*60)

except Exception as e:
    print(f"Error: {e}")
    db.rollback()
    raise
finally:
    db.close()

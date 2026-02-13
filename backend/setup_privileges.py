"""
Script to create ALL system privileges and properly map them to roles.
Run from backend directory: python setup_privileges.py
"""
import sys
sys.path.insert(0, '.')

from app.database import SessionLocal
from app.models import Role, Privilege

db = SessionLocal()

# Complete list of all system privileges
ALL_PRIVILEGES = [
    # USER Management
    {"code": "USER_READ", "resource": "USER", "action": "READ", "description": "View users list"},
    {"code": "USER_CREATE", "resource": "USER", "action": "CREATE", "description": "Create new users"},
    {"code": "USER_EDIT", "resource": "USER", "action": "EDIT", "description": "Edit user details"},
    {"code": "USER_DELETE", "resource": "USER", "action": "DELETE", "description": "Delete users"},
    {"code": "USER_APPROVE", "resource": "USER", "action": "APPROVE", "description": "Approve pending users"},
    
    # ROLE Management
    {"code": "ROLE_READ", "resource": "ROLE", "action": "READ", "description": "View roles"},
    {"code": "ROLE_CREATE", "resource": "ROLE", "action": "CREATE", "description": "Create new roles"},
    {"code": "ROLE_EDIT", "resource": "ROLE", "action": "EDIT", "description": "Edit role privileges"},
    {"code": "ROLE_DELETE", "resource": "ROLE", "action": "DELETE", "description": "Delete roles"},
    
    # POST Management
    {"code": "POST_READ", "resource": "POST", "action": "READ", "description": "View posts"},
    {"code": "POST_CREATE", "resource": "POST", "action": "CREATE", "description": "Create posts"},
    {"code": "POST_EDIT", "resource": "POST", "action": "EDIT", "description": "Edit any posts"},
    {"code": "POST_EDIT_OWN", "resource": "POST", "action": "EDIT_OWN", "description": "Edit own posts only"},
    {"code": "POST_DELETE", "resource": "POST", "action": "DELETE", "description": "Delete posts"},
    {"code": "POST_PUBLISH", "resource": "POST", "action": "PUBLISH", "description": "Publish posts"},
    
    # MEDIA Management
    {"code": "MEDIA_READ", "resource": "MEDIA", "action": "READ", "description": "View media files"},
    {"code": "MEDIA_UPLOAD", "resource": "MEDIA", "action": "UPLOAD", "description": "Upload media files"},
    {"code": "MEDIA_DELETE", "resource": "MEDIA", "action": "DELETE", "description": "Delete media files"},
    
    # COMMENT Management
    {"code": "COMMENT_READ", "resource": "COMMENT", "action": "READ", "description": "View comments"},
    {"code": "COMMENT_CREATE", "resource": "COMMENT", "action": "CREATE", "description": "Create comments"},
    {"code": "COMMENT_MODERATE", "resource": "COMMENT", "action": "MODERATE", "description": "Moderate comments"},
    {"code": "COMMENT_DELETE", "resource": "COMMENT", "action": "DELETE", "description": "Delete comments"},
    
    # CONTENT Workflow
    {"code": "CONTENT_APPROVE", "resource": "CONTENT", "action": "APPROVE", "description": "Approve content for publishing"},
    {"code": "CONTENT_PUBLISH", "resource": "CONTENT", "action": "PUBLISH", "description": "Publish content to production"},
    {"code": "CONTENT_DEPLOY", "resource": "CONTENT", "action": "DEPLOY", "description": "Deploy content to live"},
    
    # SETTINGS Management
    {"code": "SETTINGS_READ", "resource": "SETTINGS", "action": "READ", "description": "View settings"},
    {"code": "SETTINGS_EDIT", "resource": "SETTINGS", "action": "EDIT", "description": "Modify settings"},
    
    # SECURITY Management
    {"code": "SECURITY_READ", "resource": "SECURITY", "action": "READ", "description": "View security settings"},
    {"code": "SECURITY_EDIT", "resource": "SECURITY", "action": "EDIT", "description": "Modify security settings"},
    
    # AUDIT Management
    {"code": "AUDIT_READ", "resource": "AUDIT", "action": "READ", "description": "View audit logs"},
    {"code": "AUDIT_EXPORT", "resource": "AUDIT", "action": "EXPORT", "description": "Export audit logs"},
    
    # INSTANCE Management
    {"code": "INSTANCE_READ", "resource": "INSTANCE", "action": "READ", "description": "View instances"},
    {"code": "INSTANCE_CREATE", "resource": "INSTANCE", "action": "CREATE", "description": "Create instances"},
    {"code": "INSTANCE_DELETE", "resource": "INSTANCE", "action": "DELETE", "description": "Delete/archive instances"},
    
    # DELTA Management
    {"code": "DELTA_READ", "resource": "DELTA", "action": "READ", "description": "View deltas/changes"},
    {"code": "DELTA_APPROVE", "resource": "DELTA", "action": "APPROVE", "description": "Approve deltas"},
    {"code": "DELTA_REJECT", "resource": "DELTA", "action": "REJECT", "description": "Reject deltas"},
    
    # SNAPSHOT Management
    {"code": "SNAPSHOT_READ", "resource": "SNAPSHOT", "action": "READ", "description": "View snapshots"},
    {"code": "SNAPSHOT_CREATE", "resource": "SNAPSHOT", "action": "CREATE", "description": "Create snapshots"},
    {"code": "SNAPSHOT_VALIDATE", "resource": "SNAPSHOT", "action": "VALIDATE", "description": "Validate snapshots"},
    {"code": "SNAPSHOT_PROMOTE", "resource": "SNAPSHOT", "action": "PROMOTE", "description": "Promote snapshots to live"},
    
    # WORKSPACE Management
    {"code": "WORKSPACE_READ", "resource": "WORKSPACE", "action": "READ", "description": "View workspace"},
    {"code": "WORKSPACE_MANAGE", "resource": "WORKSPACE", "action": "MANAGE", "description": "Manage workspace (start/stop)"},
    
    # System-level
    {"code": "ELEVATED_ADMIN", "resource": "SYSTEM", "action": "ELEVATED", "description": "Super Admin elevated privileges"},
]

# Role privilege mappings - comprehensive
ROLE_PRIVILEGES = {
    "ROLE_SUPER_ADMIN": [
        # ALL privileges
        "ELEVATED_ADMIN",
        # Users
        "USER_READ", "USER_CREATE", "USER_EDIT", "USER_DELETE", "USER_APPROVE",
        # Roles
        "ROLE_READ", "ROLE_CREATE", "ROLE_EDIT", "ROLE_DELETE",
        # Posts
        "POST_READ", "POST_CREATE", "POST_EDIT", "POST_EDIT_OWN", "POST_DELETE", "POST_PUBLISH",
        # Media
        "MEDIA_READ", "MEDIA_UPLOAD", "MEDIA_DELETE",
        # Comments
        "COMMENT_READ", "COMMENT_CREATE", "COMMENT_MODERATE", "COMMENT_DELETE",
        # Content Workflow
        "CONTENT_APPROVE", "CONTENT_PUBLISH", "CONTENT_DEPLOY",
        # Settings
        "SETTINGS_READ", "SETTINGS_EDIT",
        # Security
        "SECURITY_READ", "SECURITY_EDIT",
        # Audit
        "AUDIT_READ", "AUDIT_EXPORT",
        # Instances
        "INSTANCE_READ", "INSTANCE_CREATE", "INSTANCE_DELETE",
        # Deltas
        "DELTA_READ", "DELTA_APPROVE", "DELTA_REJECT",
        # Snapshots
        "SNAPSHOT_READ", "SNAPSHOT_CREATE", "SNAPSHOT_VALIDATE", "SNAPSHOT_PROMOTE",
        # Workspace
        "WORKSPACE_READ", "WORKSPACE_MANAGE",
    ],
    "ROLE_ADMINISTRATOR": [
        # Users (no delete)
        "USER_READ", "USER_CREATE", "USER_EDIT", "USER_APPROVE",
        # Roles (read only)
        "ROLE_READ",
        # Posts
        "POST_READ", "POST_CREATE", "POST_EDIT", "POST_EDIT_OWN", "POST_DELETE", "POST_PUBLISH",
        # Media
        "MEDIA_READ", "MEDIA_UPLOAD", "MEDIA_DELETE",
        # Comments
        "COMMENT_READ", "COMMENT_CREATE", "COMMENT_MODERATE", "COMMENT_DELETE",
        # Content Workflow
        "CONTENT_APPROVE", "CONTENT_PUBLISH",
        # Settings
        "SETTINGS_READ", "SETTINGS_EDIT",
        # Security (read only)
        "SECURITY_READ",
        # Audit
        "AUDIT_READ",
        # Instances
        "INSTANCE_READ", "INSTANCE_CREATE",
        # Deltas
        "DELTA_READ", "DELTA_APPROVE", "DELTA_REJECT",
        # Snapshots
        "SNAPSHOT_READ", "SNAPSHOT_CREATE", "SNAPSHOT_VALIDATE",
        # Workspace
        "WORKSPACE_READ", "WORKSPACE_MANAGE",
    ],
    "ROLE_EDITOR": [
        # Posts
        "POST_READ", "POST_CREATE", "POST_EDIT", "POST_EDIT_OWN", "POST_DELETE", "POST_PUBLISH",
        # Media
        "MEDIA_READ", "MEDIA_UPLOAD",
        # Comments
        "COMMENT_READ", "COMMENT_CREATE", "COMMENT_MODERATE",
        # Content Workflow
        "CONTENT_APPROVE",
        # Deltas
        "DELTA_READ",
        # Workspace
        "WORKSPACE_READ", "WORKSPACE_MANAGE",
    ],
    "ROLE_AUTHOR": [
        # Posts (own only + publish)
        "POST_READ", "POST_CREATE", "POST_EDIT_OWN", "POST_PUBLISH",
        # Media
        "MEDIA_READ", "MEDIA_UPLOAD",
        # Comments
        "COMMENT_READ", "COMMENT_CREATE",
        # Deltas
        "DELTA_READ",
        # Workspace
        "WORKSPACE_READ", "WORKSPACE_MANAGE",
    ],
    "ROLE_CONTRIBUTOR": [
        # Posts (create and edit own, no publish)
        "POST_READ", "POST_CREATE", "POST_EDIT_OWN",
        # Media (read only)
        "MEDIA_READ",
        # Comments
        "COMMENT_READ", "COMMENT_CREATE",
        # Workspace
        "WORKSPACE_READ", "WORKSPACE_MANAGE",
    ],
    "ROLE_SUBSCRIBER": [
        # Read content
        "POST_READ",
        # Comments
        "COMMENT_READ", "COMMENT_CREATE",
        # Workspace
        "WORKSPACE_READ",
    ],
    "ROLE_VIEWER": [
        # Read-only access
        "POST_READ",
        "MEDIA_READ",
        "COMMENT_READ",
    ],
}

try:
    # 1. Create or update all privileges
    print("Creating/updating privileges...")
    all_privileges = {}
    
    for priv_data in ALL_PRIVILEGES:
        existing = db.query(Privilege).filter(Privilege.code == priv_data["code"]).first()
        
        if existing:
            existing.resource = priv_data["resource"]
            existing.action = priv_data["action"]
            existing.description = priv_data["description"]
            all_privileges[priv_data["code"]] = existing
        else:
            priv = Privilege(**priv_data)
            db.add(priv)
            all_privileges[priv_data["code"]] = priv
            print(f"  Created: {priv_data['code']}")
    
    db.commit()
    print(f"Total privileges: {len(all_privileges)}")
    
    # 2. Update role privilege assignments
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
        missing = []
        for code in priv_codes:
            if code in all_privileges:
                role.privileges.append(all_privileges[code])
                assigned.append(code)
            else:
                missing.append(code)
        
        print(f"\n{role.name} ({role_id}):")
        print(f"  Privileges: {len(assigned)}")
        if missing:
            print(f"  Missing: {missing}")
    
    db.commit()
    
    # 3. Print summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    for role_id, priv_codes in ROLE_PRIVILEGES.items():
        role = db.query(Role).filter(Role.id == role_id).first()
        if role:
            print(f"  {role.name}: {len(role.privileges)} privileges")
    
    print("\n✅ All privileges and role mappings updated successfully!")

except Exception as e:
    print(f"Error: {e}")
    db.rollback()
    raise
finally:
    db.close()

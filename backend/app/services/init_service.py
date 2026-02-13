from sqlalchemy.orm import Session
from .. import models
from ..database import SessionLocal

def init_db_data(db: Session = None):
    """
    Initialize database with standard roles and privileges.
    Safe to run multiple times (idempotent checks).
    """
    if db is None:
        db = SessionLocal()
        should_close = True
    else:
        should_close = False
        
    try:
        # Define Standard Privileges
        privileges = [
            # User Management
            {"code": "USER_READ", "resource": "USER", "action": "READ", "description": "View users list"},
            {"code": "USER_CREATE", "resource": "USER", "action": "CREATE", "description": "Create new users"},
            {"code": "USER_EDIT", "resource": "USER", "action": "EDIT", "description": "Edit existing users"},
            {"code": "USER_DELETE", "resource": "USER", "action": "DELETE", "description": "Delete users"},
            
            # Role Management
            {"code": "ROLE_READ", "resource": "ROLE", "action": "READ", "description": "View roles"},
            {"code": "ROLE_EDIT", "resource": "ROLE", "action": "EDIT", "description": "Edit roles"},
            
            # Content (General)
            {"code": "CONTENT_READ", "resource": "CONTENT", "action": "READ", "description": "View content"},
            {"code": "CONTENT_CREATE", "resource": "CONTENT", "action": "CREATE", "description": "Create new content"},
            {"code": "CONTENT_EDIT", "resource": "CONTENT", "action": "EDIT", "description": "Edit any content"},
            {"code": "CONTENT_EDIT_OWN", "resource": "CONTENT", "action": "EDIT_OWN", "description": "Edit own content"},
            {"code": "CONTENT_DELETE", "resource": "CONTENT", "action": "DELETE", "description": "Delete any content"},
            {"code": "CONTENT_PUBLISH", "resource": "CONTENT", "action": "PUBLISH", "description": "Publish content"},
            
            # Git Workflow Specific
            {"code": "CONTENT_APPROVE", "resource": "CONTENT", "action": "APPROVE", "description": "Approve content in workflow"},
            {"code": "CONTENT_DEPLOY", "resource": "CONTENT", "action": "DEPLOY", "description": "Deploy content to production"},
            
            # Media & Comments
            {"code": "MEDIA_UPLOAD", "resource": "MEDIA", "action": "UPLOAD", "description": "Upload media files"},
            {"code": "COMMENT_MODERATE", "resource": "COMMENT", "action": "MODERATE", "description": "Moderate comments"},
            
            # Generic System
            {"code": "PROFILE_MANAGE", "resource": "USER", "action": "MANAGE_SELF", "description": "Manage own profile"},
            {"code": "ELEVATED_ADMIN", "resource": "SYSTEM", "action": "ADMIN", "description": "Elevated admin privileges"},
            
            # WP Specific alignment
            {"code": "NETWORK_MANAGE", "resource": "SYSTEM", "action": "MANAGE", "description": "Super Admin Network manage"},
            {"code": "SETTINGS_EDIT", "resource": "SYSTEM", "action": "EDIT", "description": "Edit site settings"},
            {"code": "PLUGIN_INSTALL", "resource": "SYSTEM", "action": "INSTALL", "description": "Install plugins"},
            {"code": "THEME_CUSTOMIZE", "resource": "SYSTEM", "action": "CUSTOMIZE", "description": "Customize themes"}
        ]
        
        for priv_data in privileges:
            existing = db.query(models.Privilege).filter(models.Privilege.code == priv_data["code"]).first()
            if not existing:
                priv = models.Privilege(**priv_data)
                db.add(priv)
        db.commit()

        # Define Roles
        roles_data = [
            {"id": "ROLE_SUPER_ADMIN", "name": "Super Admin", "description": "Full network control", "is_system_role": True},
            {"id": "ROLE_ADMINISTRATOR", "name": "Administrator", "description": "Site control", "is_system_role": True},
            {"id": "ROLE_EDITOR", "name": "Editor", "description": "Content manager", "is_system_role": True},
            {"id": "ROLE_AUTHOR", "name": "Author", "description": "Publish own posts", "is_system_role": True},
            {"id": "ROLE_CONTRIBUTOR", "name": "Contributor", "description": "Write draft posts", "is_system_role": True},
            {"id": "ROLE_SUBSCRIBER", "name": "Subscriber", "description": "Read only user", "is_system_role": True},
            {"id": "ROLE_VIEWER", "name": "Viewer", "description": "Public viewer", "is_system_role": True},
        ]

        for role_data in roles_data:
            existing = db.query(models.Role).filter(models.Role.id == role_data["id"]).first()
            if not existing:
                role = models.Role(**role_data)
                db.add(role)
        db.commit()

        # Assign Privileges to Roles
        
        # 1. Subscriber & Viewer: Read + Profile
        for r_id in ["ROLE_SUBSCRIBER", "ROLE_VIEWER"]:
            role = db.query(models.Role).filter(models.Role.id == r_id).first()
            if role:
                target_privs = ["CONTENT_READ", "PROFILE_MANAGE"]
                # Viewer might also explicitly get USER_READ if dashboard needs it, usually Subscriber does.
                if r_id == "ROLE_VIEWER":
                    target_privs.extend(["USER_READ", "ROLE_READ"]) # As per original implementation
                
                for code in target_privs:
                    priv = db.query(models.Privilege).filter(models.Privilege.code == code).first()
                    if priv and priv not in role.privileges:
                        role.privileges.append(priv)
        
        # 2. Contributor: Write Drafts (Create + Edit Own)
        role = db.query(models.Role).filter(models.Role.id == "ROLE_CONTRIBUTOR").first()
        if role:
            target_privs = ["CONTENT_READ", "CONTENT_CREATE", "CONTENT_EDIT_OWN", "PROFILE_MANAGE"]
            for code in target_privs:
                priv = db.query(models.Privilege).filter(models.Privilege.code == code).first()
                if priv and priv not in role.privileges:
                    role.privileges.append(priv)

        # 3. Author: Publish Own + Media
        role = db.query(models.Role).filter(models.Role.id == "ROLE_AUTHOR").first()
        if role:
            # Authors can do everything contributors can + Upload + Publish (in theory, but Git flow restricts publish)
            target_privs = ["CONTENT_READ", "CONTENT_CREATE", "CONTENT_EDIT_OWN", "PROFILE_MANAGE", "MEDIA_UPLOAD", "CONTENT_PUBLISH"]
            for code in target_privs:
                priv = db.query(models.Privilege).filter(models.Privilege.code == code).first()
                if priv and priv not in role.privileges:
                    role.privileges.append(priv)

        # 4. Editor: Manage Content + Comments
        role = db.query(models.Role).filter(models.Role.id == "ROLE_EDITOR").first()
        if role:
            target_privs = [
                "USER_READ", "CONTENT_READ", "CONTENT_CREATE", "CONTENT_EDIT", "CONTENT_EDIT_OWN", 
                "CONTENT_DELETE", "MEDIA_UPLOAD", "COMMENT_MODERATE", "PROFILE_MANAGE"
            ]
            for code in target_privs:
                priv = db.query(models.Privilege).filter(models.Privilege.code == code).first()
                if priv and priv not in role.privileges:
                    role.privileges.append(priv)

        # 5. Administrators: Everything except maybe Deploy? (Requirement: Super Admin deploys)
        # But Admin has "53 privileges".
        admin_roles = ["ROLE_SUPER_ADMIN", "ROLE_ADMINISTRATOR"]
        all_privs = db.query(models.Privilege).all()
        
        for role_id in admin_roles:
            role = db.query(models.Role).filter(models.Role.id == role_id).first()
            if role:
                for priv in all_privs:
                    if priv not in role.privileges:
                        role.privileges.append(priv)
        db.commit()
        
        # Seed Users
        from ..utils import get_password_hash
        
        # Super Admin User
        admin_email = "admin@example.com"
        admin_user = db.query(models.User).filter(models.User.email == admin_email).first()
        if not admin_user:
            admin_user = models.User(
                id="u-admin-seed",
                email=admin_email,
                hashed_password=get_password_hash("AdminPass123!"), 
                display_name="Administrator",
                status="ACTIVE"
            )
            db.add(admin_user)
            db.commit() 
            
            # Assign Administrator Role (matching credentials.txt role name roughly)
            # credentials.txt says ROLE_ADMINISTRATOR for admin@example.com
            admin_role = db.query(models.Role).filter(models.Role.id == "ROLE_ADMINISTRATOR").first()
            if admin_role:
                admin_user.roles.append(admin_role)
            # Also give super admin for testing? credentials.txt implies super@example.com is SUPER_ADMIN
            # Let's seed super@example.com too as per file
            db.commit()

        # Super User (ROLE_SUPER_ADMIN)
        super_email = "super@example.com"
        super_user = db.query(models.User).filter(models.User.email == super_email).first()
        if not super_user:
            super_user = models.User(
                id="u-super-seed",
                email=super_email,
                hashed_password=get_password_hash("SuperPass123!"), 
                display_name="Super Admin",
                status="ACTIVE"
            )
            db.add(super_user)
            db.commit()
            
            super_role = db.query(models.Role).filter(models.Role.id == "ROLE_SUPER_ADMIN").first()
            if super_role:
                super_user.roles.append(super_role)
            db.commit()

        # Editor User
        editor_email = "editor@example.com"
        editor_user = db.query(models.User).filter(models.User.email == editor_email).first()
        if not editor_user:
            editor_user = models.User(
                id="u-editor-seed",
                email=editor_email,
                hashed_password=get_password_hash("EditorPass123!"),
                display_name="Content Editor",
                status="ACTIVE"
            )
            db.add(editor_user)
            db.commit()
            
            editor_role = db.query(models.Role).filter(models.Role.id == "ROLE_EDITOR").first()
            if editor_role:
                editor_user.roles.append(editor_role)
            db.commit()
    except Exception as e:
        print(f"Init DB Error: {e}")
    finally:
        if should_close:
            db.close()

from sqlalchemy.orm import Session
from app import models, crud, schemas, database, utils

def seed_data():
    db = database.SessionLocal()
    
    # Check if data exists
    if db.query(models.User).first():
        print("Data already seems to exist.")
        return

    print("Seeding data...")

    # Create Privileges - Comprehensive list for WordPress integration
    privileges_list = [
        # Post privileges
        {"code": "POST_READ", "resource": "POST", "action": "READ", "description": "Read posts"},
        {"code": "POST_CREATE", "resource": "POST", "action": "CREATE", "description": "Create own posts"},
        {"code": "POST_EDIT", "resource": "POST", "action": "EDIT", "description": "Edit own posts"},
        {"code": "POST_EDIT_OTHERS", "resource": "POST", "action": "EDIT_OTHERS", "description": "Edit others posts"},
        {"code": "POST_PUBLISH", "resource": "POST", "action": "PUBLISH", "description": "Publish posts"},
        {"code": "POST_DELETE", "resource": "POST", "action": "DELETE", "description": "Delete own posts"},
        {"code": "POST_DELETE_OTHERS", "resource": "POST", "action": "DELETE_OTHERS", "description": "Delete others posts"},
        
        # Page privileges
        {"code": "PAGE_READ", "resource": "PAGE", "action": "READ", "description": "Read pages"},
        {"code": "PAGE_CREATE", "resource": "PAGE", "action": "CREATE", "description": "Create pages"},
        {"code": "PAGE_EDIT", "resource": "PAGE", "action": "EDIT", "description": "Edit pages"},
        {"code": "PAGE_DELETE", "resource": "PAGE", "action": "DELETE", "description": "Delete pages"},
        
        # Media privileges
        {"code": "MEDIA_READ", "resource": "MEDIA", "action": "READ", "description": "View media library"},
        {"code": "MEDIA_UPLOAD", "resource": "MEDIA", "action": "UPLOAD", "description": "Upload files"},
        {"code": "MEDIA_DELETE", "resource": "MEDIA", "action": "DELETE", "description": "Delete media"},
        
        # Comment privileges
        {"code": "COMMENT_READ", "resource": "COMMENT", "action": "READ", "description": "Read comments"},
        {"code": "COMMENT_MODERATE", "resource": "COMMENT", "action": "MODERATE", "description": "Moderate comments"},
        
        # Category/Tag privileges
        {"code": "TAXONOMY_MANAGE", "resource": "TAXONOMY", "action": "MANAGE", "description": "Manage categories and tags"},
        
        # User privileges
        {"code": "USER_READ", "resource": "USER", "action": "READ", "description": "View users"},
        {"code": "USER_CREATE", "resource": "USER", "action": "CREATE", "description": "Create users"},
        {"code": "USER_EDIT", "resource": "USER", "action": "EDIT", "description": "Edit users"},
        {"code": "USER_DELETE", "resource": "USER", "action": "DELETE", "description": "Delete users"},
        {"code": "USER_ROLE_ASSIGN", "resource": "USER", "action": "ROLE_ASSIGN", "description": "Assign roles to users"},
        
        # Role privileges
        {"code": "ROLE_READ", "resource": "ROLE", "action": "READ", "description": "View roles"},
        {"code": "ROLE_CREATE", "resource": "ROLE", "action": "CREATE", "description": "Create roles"},
        {"code": "ROLE_EDIT", "resource": "ROLE", "action": "EDIT", "description": "Edit roles"},
        {"code": "ROLE_DELETE", "resource": "ROLE", "action": "DELETE", "description": "Delete roles"},
        
        # Plugin privileges
        {"code": "PLUGIN_READ", "resource": "PLUGIN", "action": "READ", "description": "View plugins"},
        {"code": "PLUGIN_INSTALL", "resource": "PLUGIN", "action": "INSTALL", "description": "Install plugins"},
        {"code": "PLUGIN_ACTIVATE", "resource": "PLUGIN", "action": "ACTIVATE", "description": "Activate/deactivate plugins"},
        {"code": "PLUGIN_DELETE", "resource": "PLUGIN", "action": "DELETE", "description": "Delete plugins"},
        {"code": "PLUGIN_EDIT", "resource": "PLUGIN", "action": "EDIT", "description": "Edit plugin files"},
        
        # Theme privileges
        {"code": "THEME_READ", "resource": "THEME", "action": "READ", "description": "View themes"},
        {"code": "THEME_INSTALL", "resource": "THEME", "action": "INSTALL", "description": "Install themes"},
        {"code": "THEME_SWITCH", "resource": "THEME", "action": "SWITCH", "description": "Switch themes"},
        {"code": "THEME_EDIT", "resource": "THEME", "action": "EDIT", "description": "Edit theme files"},
        {"code": "THEME_CUSTOMIZE", "resource": "THEME", "action": "CUSTOMIZE", "description": "Customize theme options"},
        
        # Settings/Security privileges
        {"code": "SETTINGS_READ", "resource": "SETTINGS", "action": "READ", "description": "View site settings"},
        {"code": "SETTINGS_EDIT", "resource": "SETTINGS", "action": "EDIT", "description": "Edit site settings"},
        {"code": "SECURITY_READ", "resource": "SECURITY", "action": "READ", "description": "View security settings"},
        {"code": "SECURITY_EDIT", "resource": "SECURITY", "action": "EDIT", "description": "Edit security settings"},
        
        # Network/Multisite privileges (Super Admin only)
        {"code": "NETWORK_MANAGE", "resource": "NETWORK", "action": "MANAGE", "description": "Manage network settings"},
        {"code": "SITE_CREATE", "resource": "SITE", "action": "CREATE", "description": "Create new sites"},
        {"code": "SITE_DELETE", "resource": "SITE", "action": "DELETE", "description": "Delete sites"},
        
        # Tools privileges
        {"code": "TOOLS_IMPORT", "resource": "TOOLS", "action": "IMPORT", "description": "Import content"},
        {"code": "TOOLS_EXPORT", "resource": "TOOLS", "action": "EXPORT", "description": "Export content"},
        
        # Audit privileges
        {"code": "AUDIT_VIEW", "resource": "AUDIT", "action": "VIEW", "description": "View audit logs"},
        {"code": "AUDIT_READ", "resource": "AUDIT", "action": "READ", "description": "Read audit logs"},
        
        # Profile privileges
        {"code": "PROFILE_READ", "resource": "PROFILE", "action": "READ", "description": "View own profile"},
        {"code": "PROFILE_EDIT", "resource": "PROFILE", "action": "EDIT", "description": "Edit own profile"},
    ]

    for p in privileges_list:
        crud.create_privilege(db, schemas.PrivilegeCreate(**p))
    
    # Fetch all privileges for role assignment
    all_privs = {p.code: p for p in crud.get_privileges(db)}

    # ======================
    # CREATE WORDPRESS ROLES
    # ======================
    
    # 1️⃣ SUPER ADMIN (Network Admin - Highest Authority)
    super_admin_role = crud.create_role(db, schemas.RoleCreate(
        id="ROLE_SUPER_ADMIN", 
        name="Super Admin", 
        description="Full control over entire network (multisite). Highest authority.",
        is_system_role=True
    ))
    # Super Admin gets ALL privileges
    super_admin_role.privileges = list(all_privs.values())
    
    # 2️⃣ ADMINISTRATOR (Single-site admin)
    admin_role = crud.create_role(db, schemas.RoleCreate(
        id="ROLE_ADMINISTRATOR", 
        name="Administrator", 
        description="Full site control. Can manage users, plugins, themes, and all content.",
        is_system_role=True
    ))
    admin_privs = [
        # All content
        "POST_READ", "POST_CREATE", "POST_EDIT", "POST_EDIT_OTHERS", "POST_PUBLISH", "POST_DELETE", "POST_DELETE_OTHERS",
        "PAGE_READ", "PAGE_CREATE", "PAGE_EDIT", "PAGE_DELETE",
        "MEDIA_READ", "MEDIA_UPLOAD", "MEDIA_DELETE",
        "COMMENT_READ", "COMMENT_MODERATE",
        "TAXONOMY_MANAGE",
        # Users
        "USER_READ", "USER_CREATE", "USER_EDIT", "USER_DELETE", "USER_ROLE_ASSIGN",
        # Roles
        "ROLE_READ", "ROLE_CREATE", "ROLE_EDIT", "ROLE_DELETE",
        # Plugins & Themes
        "PLUGIN_READ", "PLUGIN_INSTALL", "PLUGIN_ACTIVATE", "PLUGIN_DELETE", "PLUGIN_EDIT",
        "THEME_READ", "THEME_INSTALL", "THEME_SWITCH", "THEME_EDIT", "THEME_CUSTOMIZE",
        # Settings
        "SETTINGS_READ", "SETTINGS_EDIT", "SECURITY_READ", "SECURITY_EDIT",
        # Tools
        "TOOLS_IMPORT", "TOOLS_EXPORT",
        # Audit
        "AUDIT_VIEW", "AUDIT_READ",
        # Profile
        "PROFILE_READ", "PROFILE_EDIT",
    ]
    admin_role.privileges = [all_privs[p] for p in admin_privs if p in all_privs]
    
    # 3️⃣ EDITOR (Content authority)
    editor_role = crud.create_role(db, schemas.RoleCreate(
        id="ROLE_EDITOR", 
        name="Editor", 
        description="Content manager. Can publish, edit, delete any post/page. Moderate comments.",
        is_system_role=True
    ))
    editor_privs = [
        # Full content control
        "POST_READ", "POST_CREATE", "POST_EDIT", "POST_EDIT_OTHERS", "POST_PUBLISH", "POST_DELETE", "POST_DELETE_OTHERS",
        "PAGE_READ", "PAGE_CREATE", "PAGE_EDIT", "PAGE_DELETE",
        "MEDIA_READ", "MEDIA_UPLOAD", "MEDIA_DELETE",
        "COMMENT_READ", "COMMENT_MODERATE",
        "TAXONOMY_MANAGE",
        # Profile
        "PROFILE_READ", "PROFILE_EDIT",
    ]
    editor_role.privileges = [all_privs[p] for p in editor_privs if p in all_privs]
    
    # 4️⃣ AUTHOR (Independent content creator)
    author_role = crud.create_role(db, schemas.RoleCreate(
        id="ROLE_AUTHOR", 
        name="Author", 
        description="Can write, edit, publish own posts. Upload media. Cannot edit others' content.",
        is_system_role=True
    ))
    author_privs = [
        "POST_READ", "POST_CREATE", "POST_EDIT", "POST_PUBLISH", "POST_DELETE",
        "MEDIA_READ", "MEDIA_UPLOAD",
        "COMMENT_READ",
        "PROFILE_READ", "PROFILE_EDIT",
    ]
    author_role.privileges = [all_privs[p] for p in author_privs if p in all_privs]
    
    # 5️⃣ CONTRIBUTOR (Entry-level content role)
    contributor_role = crud.create_role(db, schemas.RoleCreate(
        id="ROLE_CONTRIBUTOR", 
        name="Contributor", 
        description="Can write and edit own posts (draft only). Cannot publish or upload media.",
        is_system_role=True
    ))
    contributor_privs = [
        "POST_READ", "POST_CREATE", "POST_EDIT",
        "COMMENT_READ",
        "PROFILE_READ", "PROFILE_EDIT",
    ]
    contributor_role.privileges = [all_privs[p] for p in contributor_privs if p in all_privs]
    
    # 6️⃣ SUBSCRIBER (Read-only user)
    subscriber_role = crud.create_role(db, schemas.RoleCreate(
        id="ROLE_SUBSCRIBER", 
        name="Subscriber", 
        description="Read content and manage own profile. No content creation or admin access.",
        is_system_role=True
    ))
    subscriber_privs = [
        "POST_READ",
        "COMMENT_READ",
        "PROFILE_READ", "PROFILE_EDIT",
    ]
    subscriber_role.privileges = [all_privs[p] for p in subscriber_privs if p in all_privs]
    
    db.commit()

    # ===================
    # CREATE SAMPLE USERS
    # ===================
    
    # Super Admin User
    super_admin_user = schemas.UserCreate(
        id="u-superadmin",
        email="superadmin@company.com",
        display_name="Super Admin",
        password="password123",
        status="ACTIVE"
    )
    db_super_admin = crud.create_user(db, super_admin_user)
    db_super_admin.roles.append(super_admin_role)
    
    # Administrator User
    admin_user = schemas.UserCreate(
        id="u-admin",
        email="admin@company.com",
        display_name="Administrator",
        password="password123",
        status="ACTIVE"
    )
    db_admin = crud.create_user(db, admin_user)
    db_admin.roles.append(admin_role)
    
    # Editor User
    editor_user = schemas.UserCreate(
        id="u-editor",
        email="editor@company.com",
        display_name="Content Editor",
        password="password123",
        status="ACTIVE"
    )
    db_editor = crud.create_user(db, editor_user)
    db_editor.roles.append(editor_role)
    
    # Author User
    author_user = schemas.UserCreate(
        id="u-author",
        email="author@company.com",
        display_name="Blog Author",
        password="password123",
        status="ACTIVE"
    )
    db_author = crud.create_user(db, author_user)
    db_author.roles.append(author_role)
    
    db.commit()

    print("=" * 50)
    print("Seeding complete!")
    print("=" * 50)
    print("Sample Users Created:")
    print("  Super Admin:    superadmin@company.com / password123")
    print("  Administrator:  admin@company.com / password123")
    print("  Editor:         editor@company.com / password123")
    print("  Author:         author@company.com / password123")
    print("=" * 50)
    
    db.close()

if __name__ == "__main__":
    models.Base.metadata.create_all(bind=database.engine)
    seed_data()


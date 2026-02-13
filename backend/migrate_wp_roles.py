"""
Migration script to add WordPress standard roles and privileges to existing MySQL database.
Run this script to add new roles without deleting existing data.
"""

from sqlalchemy.orm import Session
from app import models, crud, schemas, database

def migrate_wordpress_roles():
    db = database.SessionLocal()
    
    print("=" * 60)
    print("Adding WordPress Standard Roles and Privileges...")
    print("=" * 60)
    
    # ================================
    # NEW PRIVILEGES TO ADD
    # ================================
    new_privileges = [
        # Post privileges (new granular ones)
        {"code": "POST_EDIT_OTHERS", "resource": "POST", "action": "EDIT_OTHERS", "description": "Edit others posts"},
        {"code": "POST_DELETE_OTHERS", "resource": "POST", "action": "DELETE_OTHERS", "description": "Delete others posts"},
        
        # Page privileges
        {"code": "PAGE_READ", "resource": "PAGE", "action": "READ", "description": "Read pages"},
        {"code": "PAGE_CREATE", "resource": "PAGE", "action": "CREATE", "description": "Create pages"},
        {"code": "PAGE_EDIT", "resource": "PAGE", "action": "EDIT", "description": "Edit pages"},
        {"code": "PAGE_DELETE", "resource": "PAGE", "action": "DELETE", "description": "Delete pages"},
        
        # Comment privileges
        {"code": "COMMENT_READ", "resource": "COMMENT", "action": "READ", "description": "Read comments"},
        {"code": "COMMENT_MODERATE", "resource": "COMMENT", "action": "MODERATE", "description": "Moderate comments"},
        
        # Taxonomy privileges
        {"code": "TAXONOMY_MANAGE", "resource": "TAXONOMY", "action": "MANAGE", "description": "Manage categories and tags"},
        
        # User privileges (new)
        {"code": "USER_ROLE_ASSIGN", "resource": "USER", "action": "ROLE_ASSIGN", "description": "Assign roles to users"},
        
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
        
        # Settings privileges
        {"code": "SETTINGS_READ", "resource": "SETTINGS", "action": "READ", "description": "View site settings"},
        {"code": "SETTINGS_EDIT", "resource": "SETTINGS", "action": "EDIT", "description": "Edit site settings"},
        
        # Network/Multisite privileges
        {"code": "NETWORK_MANAGE", "resource": "NETWORK", "action": "MANAGE", "description": "Manage network settings"},
        {"code": "SITE_CREATE", "resource": "SITE", "action": "CREATE", "description": "Create new sites"},
        {"code": "SITE_DELETE", "resource": "SITE", "action": "DELETE", "description": "Delete sites"},
        
        # Tools privileges
        {"code": "TOOLS_IMPORT", "resource": "TOOLS", "action": "IMPORT", "description": "Import content"},
        {"code": "TOOLS_EXPORT", "resource": "TOOLS", "action": "EXPORT", "description": "Export content"},
        
        # Profile privileges
        {"code": "PROFILE_READ", "resource": "PROFILE", "action": "READ", "description": "View own profile"},
        {"code": "PROFILE_EDIT", "resource": "PROFILE", "action": "EDIT", "description": "Edit own profile"},
        
        # Audit (if not exists)
        {"code": "AUDIT_READ", "resource": "AUDIT", "action": "READ", "description": "Read audit logs"},
    ]
    
    # Add privileges that don't exist yet
    existing_codes = {p.code for p in db.query(models.Privilege).all()}
    added_privs = 0
    
    for p in new_privileges:
        if p["code"] not in existing_codes:
            try:
                crud.create_privilege(db, schemas.PrivilegeCreate(**p))
                print(f"  ✓ Added privilege: {p['code']}")
                added_privs += 1
            except Exception as e:
                print(f"  ✗ Failed to add {p['code']}: {e}")
    
    print(f"\nAdded {added_privs} new privileges.")
    
    # Refresh privilege list
    all_privs = {p.code: p for p in db.query(models.Privilege).all()}
    
    # ================================
    # CREATE WORDPRESS STANDARD ROLES
    # ================================
    
    existing_roles = {r.id for r in db.query(models.Role).all()}
    
    roles_to_create = [
        {
            "id": "ROLE_SUPER_ADMIN",
            "name": "Super Admin",
            "description": "Full control over entire network (multisite). Highest authority.",
            "is_system_role": True,
            "privileges": list(all_privs.keys())  # ALL privileges
        },
        {
            "id": "ROLE_ADMINISTRATOR",
            "name": "Administrator",
            "description": "Full site control. Can manage users, plugins, themes, and all content.",
            "is_system_role": True,
            "privileges": [
                "POST_READ", "POST_CREATE", "POST_EDIT", "POST_EDIT_OTHERS", "POST_PUBLISH", "POST_DELETE", "POST_DELETE_OTHERS",
                "PAGE_READ", "PAGE_CREATE", "PAGE_EDIT", "PAGE_DELETE",
                "MEDIA_READ", "MEDIA_UPLOAD", "MEDIA_DELETE",
                "COMMENT_READ", "COMMENT_MODERATE",
                "TAXONOMY_MANAGE",
                "USER_READ", "USER_CREATE", "USER_EDIT", "USER_DELETE", "USER_ROLE_ASSIGN",
                "ROLE_READ", "ROLE_CREATE", "ROLE_EDIT", "ROLE_DELETE",
                "PLUGIN_READ", "PLUGIN_INSTALL", "PLUGIN_ACTIVATE", "PLUGIN_DELETE", "PLUGIN_EDIT",
                "THEME_READ", "THEME_INSTALL", "THEME_SWITCH", "THEME_EDIT", "THEME_CUSTOMIZE",
                "SETTINGS_READ", "SETTINGS_EDIT", "SECURITY_READ", "SECURITY_EDIT",
                "TOOLS_IMPORT", "TOOLS_EXPORT",
                "AUDIT_VIEW", "AUDIT_READ",
                "PROFILE_READ", "PROFILE_EDIT",
            ]
        },
        {
            "id": "ROLE_EDITOR",
            "name": "Editor",
            "description": "Content manager. Can publish, edit, delete any post/page. Moderate comments.",
            "is_system_role": True,
            "privileges": [
                "POST_READ", "POST_CREATE", "POST_EDIT", "POST_EDIT_OTHERS", "POST_PUBLISH", "POST_DELETE", "POST_DELETE_OTHERS",
                "PAGE_READ", "PAGE_CREATE", "PAGE_EDIT", "PAGE_DELETE",
                "MEDIA_READ", "MEDIA_UPLOAD", "MEDIA_DELETE",
                "COMMENT_READ", "COMMENT_MODERATE",
                "TAXONOMY_MANAGE",
                "PROFILE_READ", "PROFILE_EDIT",
            ]
        },
        {
            "id": "ROLE_AUTHOR",
            "name": "Author",
            "description": "Can write, edit, publish own posts. Upload media. Cannot edit others' content.",
            "is_system_role": True,
            "privileges": [
                "POST_READ", "POST_CREATE", "POST_EDIT", "POST_PUBLISH", "POST_DELETE",
                "MEDIA_READ", "MEDIA_UPLOAD",
                "COMMENT_READ",
                "PROFILE_READ", "PROFILE_EDIT",
            ]
        },
        {
            "id": "ROLE_CONTRIBUTOR",
            "name": "Contributor",
            "description": "Can write and edit own posts (draft only). Cannot publish or upload media.",
            "is_system_role": True,
            "privileges": [
                "POST_READ", "POST_CREATE", "POST_EDIT",
                "COMMENT_READ",
                "PROFILE_READ", "PROFILE_EDIT",
            ]
        },
        {
            "id": "ROLE_SUBSCRIBER",
            "name": "Subscriber",
            "description": "Read content and manage own profile. No content creation or admin access.",
            "is_system_role": True,
            "privileges": [
                "POST_READ",
                "COMMENT_READ",
                "PROFILE_READ", "PROFILE_EDIT",
            ]
        },
    ]
    
    print("\n" + "=" * 60)
    print("Creating WordPress Roles...")
    print("=" * 60)
    
    for role_data in roles_to_create:
        if role_data["id"] in existing_roles:
            print(f"  ⊙ Role exists: {role_data['name']} - Updating privileges...")
            # Update existing role's privileges
            role = db.query(models.Role).filter(models.Role.id == role_data["id"]).first()
            if role:
                role.privileges = [all_privs[p] for p in role_data["privileges"] if p in all_privs]
                role.description = role_data["description"]
                db.commit()
        else:
            try:
                role = crud.create_role(db, schemas.RoleCreate(
                    id=role_data["id"],
                    name=role_data["name"],
                    description=role_data["description"],
                    is_system_role=role_data["is_system_role"]
                ))
                role.privileges = [all_privs[p] for p in role_data["privileges"] if p in all_privs]
                db.commit()
                print(f"  ✓ Created role: {role_data['name']} with {len(role.privileges)} privileges")
            except Exception as e:
                print(f"  ✗ Failed to create {role_data['name']}: {e}")
    
    # ================================
    # UPDATE EXISTING SUPER ADMIN USER
    # ================================
    print("\n" + "=" * 60)
    print("Updating Admin User...")
    print("=" * 60)
    
    # Find current admin user
    admin_user = db.query(models.User).filter(models.User.email == "admin@company.com").first()
    if admin_user:
        super_admin_role = db.query(models.Role).filter(models.Role.id == "ROLE_SUPER_ADMIN").first()
        if super_admin_role and super_admin_role not in admin_user.roles:
            admin_user.roles.append(super_admin_role)
            db.commit()
            print(f"  ✓ Added ROLE_SUPER_ADMIN to admin@company.com")
    
    print("\n" + "=" * 60)
    print("Migration Complete!")
    print("=" * 60)
    print("\nWordPress Roles Created:")
    print("  • Super Admin    - Full network control")
    print("  • Administrator  - Full site control")
    print("  • Editor         - Content authority")
    print("  • Author         - Own content creator")
    print("  • Contributor    - Draft-only creator")
    print("  • Subscriber     - Read-only user")
    print("=" * 60)
    
    db.close()

if __name__ == "__main__":
    migrate_wordpress_roles()

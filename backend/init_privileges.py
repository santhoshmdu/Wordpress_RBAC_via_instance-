import sys
import os

# Ensure backend package is in path
sys.path.append(os.getcwd())

from app.database import SessionLocal
from app import models

def init_privileges():
    db = SessionLocal()
    try:
        # Define Standard Privileges
        privileges = [
            {"code": "USER_READ", "resource": "USER", "action": "READ", "description": "View users list"},
            {"code": "USER_CREATE", "resource": "USER", "action": "CREATE", "description": "Create new users"},
            {"code": "USER_EDIT", "resource": "USER", "action": "EDIT", "description": "Edit existing users"},
            {"code": "USER_DELETE", "resource": "USER", "action": "DELETE", "description": "Delete users"},
            
            {"code": "ROLE_READ", "resource": "ROLE", "action": "READ", "description": "View roles"},
            {"code": "ROLE_EDIT", "resource": "ROLE", "action": "EDIT", "description": "Edit roles"},
            
            {"code": "CONTENT_READ", "resource": "CONTENT", "action": "READ", "description": "View content"},
            {"code": "CONTENT_EDIT", "resource": "CONTENT", "action": "EDIT", "description": "Edit content (Submit)"},
            {"code": "CONTENT_APPROVE", "resource": "CONTENT", "action": "APPROVE", "description": "Approve content"},
            {"code": "CONTENT_DEPLOY", "resource": "CONTENT", "action": "DEPLOY", "description": "Deploy content"}
        ]
        
        for priv_data in privileges:
            existing = db.query(models.Privilege).filter(models.Privilege.code == priv_data["code"]).first()
            if not existing:
                print(f"Creating privilege {priv_data['code']}...")
                priv = models.Privilege(**priv_data)
                db.add(priv)
            else:
                print(f"Privilege {priv_data['code']} exists.")
        db.commit()

        # Grant READ privileges to ROLE_VIEWER
        viewer_role = db.query(models.Role).filter(models.Role.id == "ROLE_VIEWER").first()
        if viewer_role:
            read_privs = ["USER_READ", "ROLE_READ", "CONTENT_READ"]
            for code in read_privs:
                priv = db.query(models.Privilege).filter(models.Privilege.code == code).first()
                if priv and priv not in viewer_role.privileges:
                    viewer_role.privileges.append(priv)
                    print(f"Granted {code} to ROLE_VIEWER")
            db.commit()
            print("Updated ROLE_VIEWER privileges.")
        else:
            print("ROLE_VIEWER not found.")

        # Grant FULL privileges to SUPER_ADMIN & ADMINISTRATOR (Just in case)
        admin_roles = ["ROLE_SUPER_ADMIN", "ROLE_ADMINISTRATOR"]
        for role_id in admin_roles:
            role = db.query(models.Role).filter(models.Role.id == role_id).first()
            if role:
                all_privs = db.query(models.Privilege).all()
                for priv in all_privs:
                    if priv not in role.privileges:
                        # Skip deploy for regular admin? No, privileges are fine, roles logic handles restrictions too.
                        # But for safety, maybe restrict CONTENT_DEPLOY to Super Admin only via Privileges too?
                        # My git_content.py uses ROLE checks, not PRIVILEGE checks yet.
                        # So adding privileges is mainly for Frontend visibility if Frontend uses them.
                        role.privileges.append(priv)
                db.commit()
                print(f"Granted ALL privileges to {role_id}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    init_privileges()

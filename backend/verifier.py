import requests
import json

BASE_URL = "http://127.0.0.1:8000"
ADMIN_EMAIL = "admin@company.com"
ADMIN_PASS = "password123"

def login(email, password):
    resp = requests.post(f"{BASE_URL}/auth/token", data={"username": email, "password": password})
    if resp.status_code == 200:
        return resp.json()["access_token"]
    return None

def verify_registration():
    print("\n--- Testing Registration ---")
    data = {"email": "testuser@example.com", "password": "Password123!", "display_name": "Test User"}
    resp = requests.post(f"{BASE_URL}/auth/register", json=data)
    if resp.status_code == 200:
        print("✅ Registration Successful:", resp.json())
        return resp.json()["id"]
    elif resp.status_code == 400 and "already registered" in resp.text:
         print("⚠️ User already registered, skipping creation.")
         # Need to find ID - skipping for now or assume ID
         return None
    else:
        print("❌ Registration Failed:", resp.text)
        return None

def verify_approval(user_id, admin_token):
    print("\n--- Testing Approval ---")
    headers = {"Authorization": f"Bearer {admin_token}"}
    # 1. Get Roles to assign
    roles_resp = requests.get(f"{BASE_URL}/roles", headers=headers)
    roles = roles_resp.json()
    role_id = roles[0]["id"] if roles else "ROLE_EDITOR"
    
    data = {"status": "ACTIVE", "roles": [role_id]}
    resp = requests.patch(f"{BASE_URL}/users/{user_id}/approve", json=data, headers=headers)
    if resp.status_code == 200:
        print("✅ Approval Successful:", resp.json())
    else:
        print("❌ Approval Failed:", resp.text)

def verify_role_privileges(admin_token):
    print("\n--- Testing Role Privilege Update ---")
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # 1. Get Privileges
    priv_resp = requests.get(f"{BASE_URL}/roles/privileges", headers=headers)
    all_privs = priv_resp.json()
    if not all_privs:
        print("❌ No privileges found to assign.")
        return

    # Pick 2 privileges (e.g., USER_READ, USER_EDIT)
    codes_to_assign = [p["code"] for p in all_privs[:2]]
    print(f"Assigning privileges: {codes_to_assign}")

    # 2. Update Role (ROLE_EDITOR)
    role_id = "ROLE_EDITOR"
    resp = requests.put(f"{BASE_URL}/roles/{role_id}/privileges", json=codes_to_assign, headers=headers)
    
    if resp.status_code == 200:
        updated_role = resp.json()
        print("✅ Role Update Successful:", [p["code"] for p in updated_role["privileges"]])
    else:
        print("❌ Role Update Failed:", resp.text)

def main():
    # 1. Login Admin
    token = login(ADMIN_EMAIL, ADMIN_PASS)
    if not token:
        print("❌ Admin Login Failed")
        return

    # 2. Register New User
    user_id = verify_registration()
    
    # 3. Approve User
    if user_id:
        verify_approval(user_id, token)

    # 4. Verify Role Privileges
    verify_role_privileges(token)

if __name__ == "__main__":
    main()

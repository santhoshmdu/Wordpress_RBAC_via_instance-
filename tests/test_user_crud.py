import requests
import json
import uuid
from datetime import datetime

API_URL = "http://localhost:8000"
CREDENTIALS = {
    "email": "super@example.com", 
    "password": "SuperPass123!"
}

def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")

def test_user_crud():
    print("\n=== Testing User CRUD Operations (Admin-to-User Instance) ===")
    
    # 1. Login as Super Admin
    log("Authenticating as Super Admin...")
    try:
        resp = requests.post(f"{API_URL}/auth/token", data={"username": CREDENTIALS["email"], "password": CREDENTIALS["password"]})
        if resp.status_code != 200:
            log(f"FAIL: Login failed: {resp.text}")
            return
        token = resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        log("SUCCESS: Authenticated")
    except Exception as e:
        log(f"FAIL: Connection Error: {e}")
        return

    # 2. Create User
    new_user_email = f"crud_test_{uuid.uuid4().hex[:6]}@example.com"
    user_payload = {
        "email": new_user_email,
        "password": "TestPassword123!",
        "display_name": "CRUD Test User",
        "roles": ["ROLE_EDITOR"] 
    }
    
    log(f"Attempting to Create User: {new_user_email}...")
    # Correct endpoint is /users/ as per users.py
    resp = requests.post(f"{API_URL}/users/", json=user_payload, headers=headers)
    
    user_id = None
    if resp.status_code in [200, 201]:
        data = resp.json()
        user_id = data['id']
        log(f"SUCCESS: User Created. ID: {user_id}")
    else:
        log(f"FAIL: Create User failed: {resp.status_code} {resp.text}")
        return

    # 3. Read User (Get List & Specific)
    log("Reading User List...")
    resp = requests.get(f"{API_URL}/users/", headers=headers)
    if resp.status_code == 200:
        users = resp.json()
        found = any(u['id'] == user_id for u in users)
        if found:
            log("SUCCESS: New user found in User List")
        else:
            log("FAIL: New user NOT found in User List")
    else:
        log(f"FAIL: List Users failed: {resp.status_code}")

    # 4. Update User
    # The users.py only has approval PATCH (/users/{id}/approve). It does NOT seem to have a generic PUT /users/{id}.
    # Let's check users.py again. 
    # It has create, list, me, approve/edit STATUS, delete.
    # It does NOT have a generic 'update profile' endpoint for admins to change names.
    # It seems 'approve_user' can update roles/status.
    
    log("Updating User Status (Approve)...")
    # Using the approve endpoint which is available: PATCH /users/{id}/approve
    update_payload = {"status": "INACTIVE"} 
    resp = requests.patch(f"{API_URL}/users/{user_id}/approve", json=update_payload, headers=headers)
    
    if resp.status_code == 200:
        updated_data = resp.json()
        if updated_data.get('status') == "INACTIVE":
            log("SUCCESS: User Status Updated")
        else:
            log(f"FAIL: User Update return data mismatch: {updated_data.get('status')}")
    else:
        log(f"FAIL: Update User failed: {resp.status_code} {resp.text}")

    # 5. Delete User
    log("Deleting User...")
    resp = requests.delete(f"{API_URL}/users/{user_id}", headers=headers)
    if resp.status_code == 200:
        log("SUCCESS: User Deleted")
    else:
        log(f"FAIL: Delete User failed: {resp.status_code} {resp.text}")

    # Verify Deletion
    resp = requests.get(f"{API_URL}/users/", headers=headers)
    # We check if ID is gone from list, because there isn't a get_single_user endpoint revealed in users.py (only 'me')
    if resp.status_code == 200:
        users = resp.json()
        found = any(u['id'] == user_id for u in users)
        if not found:
            log("SUCCESS: User gone from list after delete (Correct)")
        else:
            log("FAIL: User still exists in list")
    else:
        log(f"FAIL: Verify Delete failed: {resp.status_code}")

if __name__ == "__main__":
    test_user_crud()

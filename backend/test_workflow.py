import requests
import sys

BASE_URL = "http://localhost:8000"

def login(email, password):
    response = requests.post(f"{BASE_URL}/auth/token", data={
        "username": email,
        "password": password
    })
    if response.status_code != 200:
        print(f"Failed to login as {email}: {response.text}")
        sys.exit(1)
    return response.json()["access_token"]

def run_test():
    print("1. Logging in as Editor...")
    editor_token = login("editor@company.com", "password123")
    print("   Success.")

    print("\n2. Creating Draft Content...")
    headers_editor = {"Authorization": f"Bearer {editor_token}"}
    draft_data = {
        "title": "CLI Workflow Test",
        "slug": "cli-test",
        "body": "Content created via CLI script."
    }
    res = requests.post(f"{BASE_URL}/editor/content", json=draft_data, headers=headers_editor)
    if res.status_code != 200:
        print(f"   Failed to create content: {res.text}")
        sys.exit(1)
    content_id = res.json()["id"]
    print(f"   Created Content ID: {content_id}")
    print(f"   State: {res.json()['current_state']}")

    print("\n3. Submitting for Review...")
    res = requests.post(f"{BASE_URL}/editor/content/{content_id}/submit", headers=headers_editor)
    if res.status_code != 200:
        print(f"   Failed to submit: {res.text}")
        sys.exit(1)
    print(f"   State: {res.json()['current_state']}")

    print("\n4. Logging in as Super Admin...")
    admin_token = login("admin@company.com", "password123")
    headers_admin = {"Authorization": f"Bearer {admin_token}"}
    print("   Success.")

    print("\n5. Approving Content...")
    approve_data = {"action": "APPROVED", "comment": "LGTM via CLI"}
    res = requests.post(f"{BASE_URL}/admin/content/{content_id}/approve", json=approve_data, headers=headers_admin)
    if res.status_code != 200:
        print(f"   Failed to approve: {res.text}")
        sys.exit(1)
    print(f"   State: {res.json()['current_state']}")

    print("\n6. Creating Snapshot...")
    res = requests.post(f"{BASE_URL}/superadmin/snapshots", headers=headers_admin)
    if res.status_code != 200:
        print(f"   Failed to create snapshot: {res.text}")
        sys.exit(1)
    snapshot_id = res.json()["id"]
    print(f"   Snapshot ID: {snapshot_id}")
    print(f"   File: {res.json()['file_path']}")

    print("\n7. Triggering Deployment...")
    res = requests.post(f"{BASE_URL}/superadmin/snapshots/{snapshot_id}/deploy", headers=headers_admin)
    if res.status_code != 200:
        print(f"   Failed to deploy: {res.text}")
        sys.exit(1)
    print(f"   Snapshot Status: {res.json()['status']}")
    
    print("\n[SUCCESS] Workflow completed.")

if __name__ == "__main__":
    try:
        run_test()
    except Exception as e:
        print(f"\n[ERROR] An exception occurred: {e}")

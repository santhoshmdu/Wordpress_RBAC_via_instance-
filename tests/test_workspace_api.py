import requests
import json
import uuid
import sys

API_URL = "http://localhost:8000"
USER_CREDENTIALS = {
    "email": "editor@example.com", 
    "password": "EditorPass123!"
}

def log(msg):
    print(f"[TEST] {msg}")

def test_workspace_endpoints():
    log("=== Testing Workspace API Endpoints ===")
    
    # Authenticate
    log("Authenticating as Editor...")
    try:
        resp = requests.post(f"{API_URL}/auth/token", data={"username": USER_CREDENTIALS["email"], "password": USER_CREDENTIALS["password"]})
        if resp.status_code != 200:
            log(f"FAIL: Login failed: {resp.text}")
            return
        token = resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        log("SUCCESS: Authenticated")
    except Exception as e:
        log(f"FAIL: Authentication Error: {e}")
        return

    # 1. POST /workspace/launch
    log("\n1. Testing POST /workspace/launch")
    resp = requests.post(f"{API_URL}/workspace/launch", headers=headers)
    if resp.status_code == 200:
        data = resp.json()
        log(f"SUCCESS: Launch Workspace Response: {json.dumps(data, indent=2)}")
    else:
        log(f"FAIL: Launch Workspace: {resp.status_code} {resp.text}")

    # 2. GET /workspace/status
    log("\n2. Testing GET /workspace/status")
    resp = requests.get(f"{API_URL}/workspace/status", headers=headers)
    if resp.status_code == 200:
        data = resp.json()
        log(f"SUCCESS: Workspace Status: {json.dumps(data, indent=2)}")
    else:
        log(f"FAIL: Get Status: {resp.status_code} {resp.text}")

    # 3. POST /workspace/stop
    log("\n3. Testing POST /workspace/stop")
    resp = requests.post(f"{API_URL}/workspace/stop", headers=headers)
    if resp.status_code == 200:
        data = resp.json()
        log(f"SUCCESS: Stop Workspace: {json.dumps(data, indent=2)}")
    else:
        log(f"FAIL: Stop Workspace: {resp.status_code} {resp.text}")

    # 4. POST /workspace/auto-provision
    log("\n4. Testing POST /workspace/auto-provision")
    resp = requests.post(f"{API_URL}/workspace/auto-provision", headers=headers)
    if resp.status_code == 200:
        data = resp.json()
        log(f"SUCCESS: Auto Provision: {json.dumps(data, indent=2)}")
    else:
        log(f"FAIL: Auto Provision: {resp.status_code} {resp.text}")

    # 5. POST /workspace/commit
    log("\n5. Testing POST /workspace/commit")
    resp = requests.post(f"{API_URL}/workspace/commit", headers=headers)
    if resp.status_code == 200:
        data = resp.json()
        log(f"SUCCESS: Commit Changes: {json.dumps(data, indent=2)}")
    else:
        log(f"FAIL: Commit Changes: {resp.status_code} {resp.text}")

if __name__ == "__main__":
    test_workspace_endpoints()

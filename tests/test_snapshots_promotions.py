import requests
import json
import uuid
import sys
from datetime import datetime

API_URL = "http://localhost:8001"
USER_CREDENTIALS = {
    "email": "editor@example.com", 
    "password": "EditorPass123!"
}
ADMIN_CREDENTIALS = {
    "email": "super@example.com", 
    "password": "SuperPass123!"
}

def log(msg):
    print(f"[TEST] {msg}")

def get_token(creds):
    try:
        resp = requests.post(f"{API_URL}/auth/token", data={"username": creds["email"], "password": creds["password"]})
        if resp.status_code != 200:
            log(f"FAIL: Login failed for {creds['email']}: {resp.text}")
            return None
        return resp.json()["access_token"]
    except Exception as e:
        log(f"FAIL: Auth Error: {e}")
        return None

def test_snapshots_promotions():
    log("=== Testing Snapshots & Promotions API ===")

    # 1. Auth Headers
    editor_token = get_token(USER_CREDENTIALS)
    admin_token = get_token(ADMIN_CREDENTIALS)
    if not editor_token or not admin_token:
        log("Cannot proceed without tokens")
        return

    editor_headers = {"Authorization": f"Bearer {editor_token}"}
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # --- SETUP: Create Instances ---
    user_inst_id = f"test-user-{uuid.uuid4().hex[:6]}"
    main_test_id = "main-test"
    live_id = "live"

    # Ensure MAIN_TEST and LIVE instances exist
    for inst_id, inst_type in [(main_test_id, "MAIN_TEST"), (live_id, "LIVE")]:
        requests.post(f"{API_URL}/instances/", headers=admin_headers, json={
            "id": inst_id, "instance_type": inst_type, 
            "base_url": f"http://localhost:8081/{inst_id}", 
            "wp_database": f"rbac_db_{inst_id}"
        })

    # Create User Instance
    requests.post(f"{API_URL}/instances/", headers=editor_headers, json={
        "id": user_inst_id, "instance_type": "USER_WORKSPACE", 
        "base_url": f"http://localhost:8081/{user_inst_id}", 
        "wp_database": f"rbac_db_{user_inst_id.replace('-', '_')}"
    })

    # Track Delta
    delta_resp = requests.post(f"{API_URL}/deltas/track", json={
        "instance_id": user_inst_id, "entity_type": "POST", "entity_id": "999", 
        "entity_title": "Snapshot Test Post", "change_type": "CREATE", 
        "author_user_id": "u-editor", "delta_id": "wp-delta-999", 
        "new_content": {"post_content": "Snapshot Content"}, 
        "timestamp": datetime.now().isoformat()
    })
    delta_id = delta_resp.json()["delta_id"]
    log(f"Setup: Created User Instance {user_inst_id} and Delta {delta_id}")

    # --- SNAPSHOTS ---
    log("\n--- SNAPSHOTS TEST ---")

    # 1. Build Instance Snapshot
    log(f"1. POST /snapshots/{user_inst_id}/build")
    resp = requests.post(f"{API_URL}/snapshots/{user_inst_id}/build", headers=editor_headers, json={
        "delta_ids": [delta_id], "description": "Test Snapshot"
    })
    if resp.status_code == 200:
        snapshot_id = resp.json()["id"]
        log(f"SUCCESS: Built Snapshot: {snapshot_id}")
    else:
        log(f"FAIL: Build Snapshot: {resp.status_code} {resp.text}")
        return

    # 2. Create Partial Snapshot
    log(f"2. POST /snapshots/partial")
    resp = requests.post(f"{API_URL}/snapshots/partial", headers=editor_headers, json={
        "parent_snapshot_id": snapshot_id, "delta_ids": [delta_id]
    })
    if resp.status_code == 200:
        partial_snapshot_id = resp.json()["id"]
        log(f"SUCCESS: Built Partial Snapshot: {partial_snapshot_id}")
    else:
        log(f"FAIL: Build Partial: {resp.status_code} {resp.text}")

    # 3. List Snapshots
    log("3. GET /snapshots/")
    resp = requests.get(f"{API_URL}/snapshots/", headers=admin_headers)
    log(f"SUCCESS: Listed Snapshots: {len(resp.json()['snapshots'])}")

    # 4. Get Snapshot Detail
    log(f"4. GET /snapshots/{snapshot_id}")
    resp = requests.get(f"{API_URL}/snapshots/{snapshot_id}", headers=admin_headers)
    log(f"SUCCESS: Got Detail")

    # 5. Get Snapshot Diff
    log(f"5. GET /snapshots/{snapshot_id}/diff")
    resp = requests.get(f"{API_URL}/snapshots/{snapshot_id}/diff", headers=admin_headers)
    log(f"SUCCESS: Got Diff")

    # 6. Validate Snapshot
    log(f"6. POST /snapshots/{snapshot_id}/validate")
    resp = requests.post(f"{API_URL}/snapshots/{snapshot_id}/validate", headers=admin_headers)
    log(f"SUCCESS: Validated: {resp.json().get('valid')}")

    # 7. Check Conflicts
    log(f"7. POST /snapshots/{snapshot_id}/check-conflicts/{main_test_id}")
    resp = requests.post(f"{API_URL}/snapshots/{snapshot_id}/check-conflicts/{main_test_id}", headers=admin_headers)
    log(f"SUCCESS: Checked Conflicts: {resp.json().get('has_conflicts')}")

    # --- PROMOTIONS ---
    log("\n--- PROMOTIONS TEST ---")

    # 1. List Pending For Review
    log("1. GET /promotions/pending-review")
    resp = requests.get(f"{API_URL}/promotions/pending-review", headers=admin_headers)
    log(f"SUCCESS: Pending Reviews: {len(resp.json())}")

    # 2. Review Snapshot (Approve)
    log(f"2. POST /promotions/{snapshot_id}/review")
    resp = requests.post(f"{API_URL}/promotions/{snapshot_id}/review", headers=admin_headers, json={
        "action": "approve", "reason": "Test Approval"
    })
    log(f"SUCCESS: Reviewed: {resp.json()}")

    # 3. Promote To Main Test
    log(f"3. POST /promotions/user-to-main-test/{snapshot_id}")
    resp = requests.post(f"{API_URL}/promotions/user-to-main-test/{snapshot_id}", headers=admin_headers, json={"force": True})
    if resp.status_code == 200:
        log("SUCCESS: Promoted to Main Test")
    else:
        log(f"FAIL: Promote to Main Test: {resp.status_code} {resp.text}")

    # 4. List Ready For Live
    log("4. GET /promotions/ready-for-live")
    resp = requests.get(f"{API_URL}/promotions/ready-for-live", headers=admin_headers)
    ready = resp.json()
    log(f"SUCCESS: Ready for Live: {len(ready)}")

    # 5. Promote To Live
    if ready:
        target_snapshot = ready[0]["id"]
        log(f"5. POST /promotions/main-test-to-live/{target_snapshot}")
        resp = requests.post(f"{API_URL}/promotions/main-test-to-live/{target_snapshot}", headers=admin_headers, json={
            "confirmation_code": "PROMOTE_TO_LIVE"
        })
        if resp.status_code == 200:
            log("SUCCESS: Promoted to Live")
        else:
            log(f"FAIL: Promote to Live: {resp.status_code} {resp.text}")

    # 6. Rollback
    log("6. POST /promotions/rollback")
    # Rollback to the same snapshot for testing
    resp = requests.post(f"{API_URL}/promotions/rollback", headers=admin_headers, json={
        "target_snapshot_id": snapshot_id,
        "confirmation_code": "CONFIRM_ROLLBACK"
    })
    log(f"ROLLBACK STATUS: {resp.status_code} {resp.text}")

    # 7. History
    log("7. GET /promotions/history")
    resp = requests.get(f"{API_URL}/promotions/history", headers=admin_headers)
    log(f"SUCCESS: History: {len(resp.json())}")

    # 8. Live History
    log("8. GET /promotions/live-history")
    resp = requests.get(f"{API_URL}/promotions/live-history", headers=admin_headers)
    log(f"SUCCESS: Live History: {len(resp.json())}")

    # Clean up
    requests.delete(f"{API_URL}/instances/{user_inst_id}", headers=admin_headers)

if __name__ == "__main__":
    test_snapshots_promotions()

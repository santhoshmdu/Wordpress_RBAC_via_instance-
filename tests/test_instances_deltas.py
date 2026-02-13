import requests
import json
import uuid
import sys
from datetime import datetime

API_URL = "http://localhost:8000"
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

def test_instances_deltas():
    log("=== Testing Instances & Deltas API ===")
    
    # 1. Auth
    editor_token = get_token(USER_CREDENTIALS)
    admin_token = get_token(ADMIN_CREDENTIALS)
    if not editor_token or not admin_token:
        return

    editor_headers = {"Authorization": f"Bearer {editor_token}"}
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # --- INSTANCES ---
    log("\n--- INSTANCES TEST ---")
    
    # 1. Create Instance (Mocking what launch_workspace does internally, or direct POST)
    # The `POST /instances/` endpoint is usually for manual registration or used by launch service. 
    # Let's try to create a manual "TEST_INSTANCE" using POST /instances/
    instance_id = f"test-inst-{uuid.uuid4().hex[:6]}"
    payload = {
        "id": instance_id,
        "instance_type": "USER_WORKSPACE",
        "base_url": f"http://localhost:8081/{instance_id}",
        "wp_database": f"rbac_db_{instance_id.replace('-', '_')}"
    }
    
    log(f"1. POST /instances/ (Create {instance_id})")
    resp = requests.post(f"{API_URL}/instances/", headers=editor_headers, json=payload)
    if resp.status_code in [200, 201]:
        log(f"SUCCESS: Created Instance: {resp.json()['id']}")
    else:
        log(f"FAIL: Create Instance: {resp.status_code} {resp.text}")

    # 2. List Instances
    log("2. GET /instances/")
    resp = requests.get(f"{API_URL}/instances/", headers=editor_headers)
    if resp.status_code == 200:
        instances = resp.json()["instances"]
        log(f"SUCCESS: Listed {len(instances)} instances")
        found = any(i['id'] == instance_id for i in instances)
        if not found:
            log(f"WARNING: Created instance {instance_id} not found in list (Editor might only see own?)")
    else:
        log(f"FAIL: List Instances: {resp.status_code} {resp.text}")

    # 3. Get Instance Detail
    log(f"3. GET /instances/{instance_id}")
    resp = requests.get(f"{API_URL}/instances/{instance_id}", headers=editor_headers)
    if resp.status_code == 200:
        log(f"SUCCESS: Got Instance Detail: {resp.json()['id']}")
    else:
        log(f"FAIL: Get Instance: {resp.status_code} {resp.text}")

    # 4. Update Instance
    log(f"4. PUT /instances/{instance_id}")
    update_payload = {"base_url": f"http://localhost:8081/{instance_id}-updated"}
    # Only Admin can update?
    resp = requests.put(f"{API_URL}/instances/{instance_id}", headers=admin_headers, json=update_payload)
    if resp.status_code == 200:
        log(f"SUCCESS: Updated Instance: {resp.json()['base_url']}")
    else:
        log(f"FAIL: Update Instance: {resp.status_code} {resp.text}")

    # 5. Get Stats Overview
    log("5. GET /instances/stats/overview")
    resp = requests.get(f"{API_URL}/instances/stats/overview", headers=admin_headers)
    if resp.status_code == 200:
        log(f"SUCCESS: Stats Overview: {json.dumps(resp.json(), indent=2)}")
    else:
        log(f"FAIL: Stats Overview: {resp.status_code} {resp.text}")

    # 6. Get Instance With Stats
    log(f"6. GET /instances/{instance_id}/stats")
    resp = requests.get(f"{API_URL}/instances/{instance_id}/stats", headers=editor_headers)
    if resp.status_code == 200:
        log(f"SUCCESS: Instance Stats: {json.dumps(resp.json().get('stats', {}), indent=2)}")
    else:
        log(f"FAIL: Instance With Stats: {resp.status_code} {resp.text}")


    # --- DELTAS ---
    log("\n--- DELTAS TEST ---")

    # 1. Track Delta (Simulate WP Plugin)
    log("1. POST /deltas/track")
    delta_payload = {
        "instance_id": instance_id,
        "entity_type": "POST",
        "entity_id": "101",
        "entity_title": "Hello World",
        "change_type": "CREATE",
        "author_user_id": "u-editor", # Assuming mapping
        "delta_id": "wp-delta-123",
        "new_content": {"post_content": "This is a new post tracked via API."},
        "timestamp": datetime.now().isoformat()
    }
    # No auth for track usually? But let's check `api/deltas.py`
    # It has `db: Session = Depends(get_db)` but NO `current_user` dependency!
    # So it is public/unauthenticated (protected by IP or shared key in real world, here open).
    resp = requests.post(f"{API_URL}/deltas/track", json=delta_payload)
    if resp.status_code == 200:
        tracked_data = resp.json()
        delta_db_id = tracked_data["delta_id"]
        log(f"SUCCESS: Tracked Delta ID: {delta_db_id}")
    else:
        log(f"FAIL: Track Delta: {resp.status_code} {resp.text}")
        return # Cannot proceed if tracking failed

    # 2. List Deltas for Instance
    log(f"2. GET /deltas/{instance_id}")
    resp = requests.get(f"{API_URL}/deltas/{instance_id}", headers=editor_headers)
    if resp.status_code == 200:
        deltas = resp.json()["deltas"]
        log(f"SUCCESS: Listed {len(deltas)} Deltas")
    else:
        log(f"FAIL: List Deltas: {resp.status_code} {resp.text}")

    # 3. Get Instance Delta Summary
    log(f"3. GET /deltas/{instance_id}/summary")
    resp = requests.get(f"{API_URL}/deltas/{instance_id}/summary", headers=editor_headers)
    if resp.status_code == 200:
        log(f"SUCCESS: Summary: {resp.json()}")
    else:
        log(f"FAIL: Summary: {resp.status_code} {resp.text}")

    # 4. Get Delta Detail (by ID) -- route collision with /deltas/{instance_id}?
    # The route is /deltas/{delta_id} (int) vs /deltas/{instance_id} (str)
    # FastAPI resolves int first if defined?
    # Actually:
    # @router.get("/{instance_id}") -> list
    # @router.get("/{delta_id}") -> detail
    # If delta_id is int and instance_id is str (like UUID), it works.
    # BUT `test-inst-...` is string. `delta_db_id` is int.
    # So `GET /deltas/123` should hit detail. `GET /deltas/test-inst` should hit list.
    
    log(f"4. GET /deltas/{delta_db_id}")
    resp = requests.get(f"{API_URL}/deltas/{delta_db_id}", headers=editor_headers)
    if resp.status_code == 200:
        log(f"SUCCESS: Got Delta Detail for ID {delta_db_id}")
    else:
        log(f"FAIL: Delta Detail: {resp.status_code} {resp.text}")

    # 5. List All Deltas (Admin)
    log("5. GET /deltas/")
    resp = requests.get(f"{API_URL}/deltas/", headers=admin_headers)
    if resp.status_code == 200:
        all_deltas = resp.json()["deltas"]
        log(f"SUCCESS: Listed All Deltas: {len(all_deltas)}")
    else:
        log(f"FAIL: List All Deltas: {resp.status_code} {resp.text}")

    # 6. Update Delta
    log(f"6. PUT /deltas/{delta_db_id}")
    resp = requests.put(f"{API_URL}/deltas/{delta_db_id}", headers=admin_headers, json={"status": "IN_REVIEW"})
    if resp.status_code == 200:
        log("SUCCESS: Updated Delta")
    else:
        log(f"FAIL: Update Delta: {resp.status_code} {resp.text}")

    # 7. Approve Delta
    log(f"7. POST /deltas/{delta_db_id}/approve")
    resp = requests.post(f"{API_URL}/deltas/{delta_db_id}/approve", headers=admin_headers)
    if resp.status_code == 200:
        log("SUCCESS: Approved Delta")
    else:
        log(f"FAIL: Approve Delta: {resp.status_code} {resp.text}")
    
    # 8. Reject Delta (create another one first)
    log("8. POST /deltas/reject (Creating new delta first)")
    # Track new delta
    delta_payload['entity_id'] = "102"
    r = requests.post(f"{API_URL}/deltas/track", json=delta_payload)
    if r.status_code == 200:
        new_delta_id = r.json()['delta_id']
        resp = requests.post(f"{API_URL}/deltas/{new_delta_id}/reject", headers=admin_headers, json={"reason": "Bad content"})
        if resp.status_code == 200:
            log(f"SUCCESS: Rejected Delta {new_delta_id}")
        else:
            log(f"FAIL: Reject Delta: {resp.status_code} {resp.text}")
    
    # 9. Bulk Approve (create multiple)
    log("9. POST /deltas/bulk-approve")
    ids = []
    for i in range(3):
        delta_payload['entity_id'] = f"20{i}"
        r = requests.post(f"{API_URL}/deltas/track", json=delta_payload)
        ids.append(r.json()['delta_id'])
        
    resp = requests.post(f"{API_URL}/deltas/bulk-approve", headers=admin_headers, json={"delta_ids": ids})
    if resp.status_code == 200:
        log(f"SUCCESS: Bulk Approved: {resp.json()}")
    else:
        log(f"FAIL: Bulk Approve: {resp.status_code} {resp.text}")

    # 10. Delete Delta (Archive Instance)
    # Finally Clean up specific delta
    log(f"10. DELETE /deltas/{ids[0]}")
    resp = requests.delete(f"{API_URL}/deltas/{ids[0]}", headers=admin_headers)
    if resp.status_code == 200:
        log("SUCCESS: Deleted Delta")
    else:
        log(f"FAIL: Delete Delta: {resp.status_code} {resp.text}")

    # Clean up Instance
    log(f"11. DELETE /instances/{instance_id}")
    resp = requests.delete(f"{API_URL}/instances/{instance_id}", headers=admin_headers)
    if resp.status_code == 200:
        log("SUCCESS: Archived Instance")
    else:
        log(f"FAIL: Archive Instance: {resp.status_code} {resp.text}")

if __name__ == "__main__":
    test_instances_deltas()

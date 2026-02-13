import requests
import json
import pymysql
import sys
import os
from datetime import datetime

# Add backend to path for config access if needed
sys.path.append(os.path.join(os.getcwd(), 'backend'))
from app.core.config import settings

API_URL = "http://localhost:8000"
ADMIN_CREDENTIALS = {
    "email": "super@example.com", 
    "password": "SuperPass123!"
}
WEBHOOK_KEY = "rbac-sync-webhook-key"
TEST_POST_ID = 1
TEST_WS_DB = "rbac_db_sync_test"

def log(msg):
    print(f"[TEST] {msg}")

def get_token():
    try:
        resp = requests.post(f"{API_URL}/auth/token", data={"username": ADMIN_CREDENTIALS["email"], "password": ADMIN_CREDENTIALS["password"]})
        if resp.status_code != 200:
            log(f"FAIL: Login failed: {resp.text}")
            return None
        return resp.json()["access_token"]
    except Exception as e:
        log(f"FAIL: Auth Error: {e}")
        return None

def setup_test_db():
    log(f"Setting up test workspace database: {TEST_WS_DB}")
    db_config = settings.DB_CONNECTION_DETAILS
    conn = pymysql.connect(
        host=db_config["host"],
        user=db_config["user"],
        password=db_config["password"],
        port=db_config["port"],
        charset='utf8mb4',
        autocommit=True
    )
    with conn.cursor() as cursor:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {TEST_WS_DB}")
        cursor.execute(f"USE {TEST_WS_DB}")
        # Create minimal tables
        cursor.execute("CREATE TABLE IF NOT EXISTS wp_posts LIKE rbac_db.wp_posts")
        cursor.execute("CREATE TABLE IF NOT EXISTS wp_postmeta LIKE rbac_db.wp_postmeta")
        cursor.execute("CREATE TABLE IF NOT EXISTS wp_options LIKE rbac_db.wp_options")
        cursor.execute("CREATE TABLE IF NOT EXISTS wp_terms LIKE rbac_db.wp_posts") # Just for structure if needed
        # We need others that sync_posts_to_workspace expect
        for table in ['wp_terms', 'wp_term_taxonomy', 'wp_term_relationships', 'wp_comments', 'wp_commentmeta']:
            try:
                cursor.execute(f"CREATE TABLE IF NOT EXISTS {table} LIKE rbac_db.wp_posts") # Mocking structure
            except:
                pass
    conn.close()

def test_sync_api():
    log("=== Testing Content Sync API ===")
    token = get_token()
    if not token:
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    webhook_headers = {"X-API-Key": WEBHOOK_KEY}

    setup_test_db()

    # 1. POST /sync/all
    log("1. POST /sync/all")
    resp = requests.post(f"{API_URL}/sync/all", headers=headers)
    if resp.status_code == 200:
        log(f"SUCCESS: {resp.json()['message']}")
    else:
        log(f"FAIL: {resp.status_code} {resp.text}")

    # 2. POST /sync/post/{post_id}
    log(f"2. POST /sync/post/{TEST_POST_ID}")
    resp = requests.post(f"{API_URL}/sync/post/{TEST_POST_ID}", headers=headers)
    if resp.status_code == 200:
        log(f"SUCCESS: {resp.json()['message']}")
    else:
        log(f"FAIL: {resp.status_code} {resp.text}")

    # 3. DELETE /sync/post/{post_id}
    log(f"3. DELETE /sync/post/{TEST_POST_ID}")
    resp = requests.delete(f"{API_URL}/sync/post/{TEST_POST_ID}", headers=headers)
    if resp.status_code == 200:
        log(f"SUCCESS: {resp.json()['message']}")
    else:
        log(f"FAIL: {resp.status_code} {resp.text}")

    # 4. POST /sync/webhook/post-saved
    log("4. POST /sync/webhook/post-saved")
    resp = requests.post(f"{API_URL}/sync/webhook/post-saved", headers=webhook_headers, json={"post_id": TEST_POST_ID})
    if resp.status_code == 200:
        log(f"SUCCESS: Synced via webhook")
    else:
        log(f"FAIL: {resp.status_code} {resp.text}")

    # 5. POST /sync/webhook/post-deleted
    log("5. POST /sync/webhook/post-deleted")
    resp = requests.post(f"{API_URL}/sync/webhook/post-deleted", headers=webhook_headers, json={"post_id": TEST_POST_ID})
    if resp.status_code == 200:
        log(f"SUCCESS: Deleted via webhook")
    else:
        log(f"FAIL: {resp.status_code} {resp.text}")

    # 6. POST /sync/main-updated
    log("6. POST /sync/main-updated")
    payload = {
        "post_id": TEST_POST_ID,
        "post_title": "Synced Post",
        "version": "v1.0.1",
        "modified_at": datetime.now().isoformat()
    }
    resp = requests.post(f"{API_URL}/sync/main-updated", json=payload)
    if resp.status_code == 200:
        log(f"SUCCESS: Notified {resp.json()['notified_instances']} instances")
    else:
        log(f"FAIL: {resp.status_code} {resp.text}")

    # 7. POST /sync/push-to-all
    log("7. POST /sync/push-to-all")
    resp = requests.post(f"{API_URL}/sync/push-to-all", json={"force": True})
    if resp.status_code == 200:
        log(f"SUCCESS: {resp.json()['message']}")
    else:
        log(f"FAIL: {resp.status_code} {resp.text}")

    # 8. POST /sync/push-post/{post_id}
    log(f"8. POST /sync/push-post/{TEST_POST_ID}")
    resp = requests.post(f"{API_URL}/sync/push-post/{TEST_POST_ID}")
    if resp.status_code == 200:
        log(f"SUCCESS: {resp.json()['message']}")
    else:
        log(f"FAIL: {resp.status_code} {resp.text}")

    # 9. POST /sync/pull-post/{post_id}
    log(f"9. POST /sync/pull-post/{TEST_POST_ID}")
    # Extract target instance name from db name
    target_inst = TEST_WS_DB.replace("rbac_db_", "")
    resp = requests.post(f"{API_URL}/sync/pull-post/{TEST_POST_ID}", json={"target_instance": target_inst})
    if resp.status_code == 200:
        log(f"SUCCESS: {resp.json()['message']}")
    else:
        log(f"FAIL: {resp.status_code} {resp.text}")

def cleanup():
    log(f"Cleaning up test database: {TEST_WS_DB}")
    db_config = settings.DB_CONNECTION_DETAILS
    conn = pymysql.connect(
        host=db_config["host"],
        user=db_config["user"],
        password=db_config["password"],
        port=db_config["port"],
        charset='utf8mb4',
        autocommit=True
    )
    with conn.cursor() as cursor:
        cursor.execute(f"DROP DATABASE IF EXISTS {TEST_WS_DB}")
    conn.close()

if __name__ == "__main__":
    try:
        test_sync_api()
    finally:
        cleanup()

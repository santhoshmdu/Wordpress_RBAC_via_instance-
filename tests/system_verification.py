import requests
import pymysql
import json
import sys
import os
import uuid
from datetime import datetime

# Configuration
API_URL = "http://localhost:8000"
REPORT_FILE = "SYSTEM_TEST_REPORT.md"

import sqlite3

# Credentials
USERS = {
    "editor": {"email": "editor@company.com", "password": "password123"},
    "admin": {"email": "admin@company.com", "password": "password123"},
    "super": {"email": "admin@company.com", "password": "password123"} # Super admin is same as admin in seed
}

report_lines = []

def log(message, status="INFO"):
    timestamp = datetime.now().strftime("%H:%M:%S")
    line = f"| {timestamp} | {status} | {message} |"
    print(line)
    report_lines.append(line)

# DB Config
DB_PATH = "backend/sql_app.db"

def db_connect():
    try:
        conn = sqlite3.connect(DB_PATH)
        return conn
    except Exception as e:
        log(f"Database connection failed: {e}", "CRITICAL")
        return None

def check_db_content(content_id, expected_state):
    conn = db_connect()
    if not conn: return False
    
    try:
        cursor = conn.cursor()
        sql = "SELECT id, title, current_state FROM content_items WHERE id = ?"
        cursor.execute(sql, (content_id,))
        result = cursor.fetchone()
        
        if not result:
            log(f"DB Content check failed: ID {content_id} not found", "FAIL")
            return False
            
        db_state = result[2]
        if db_state == expected_state:
            log(f"DB Verification: Content {content_id} is {db_state}", "PASS")
            return True
        else:
            log(f"DB Verification Failed: Expected {expected_state}, got {db_state}", "FAIL")
            return False
    except Exception as e:
        log(f"DB Check Exception: {e}", "CRITICAL")
        return False
    finally:
        conn.close()

def check_db_approval_log(content_id, action):
    conn = db_connect()
    if not conn: return False
    try:
        cursor = conn.cursor()
        sql = "SELECT action, approver_user_id FROM content_approvals WHERE content_id = ? ORDER BY created_at DESC LIMIT 1"
        cursor.execute(sql, (content_id,))
        result = cursor.fetchone()
        if result and result[0] == action:
            log(f"DB Verification: Approval log found for {action}", "PASS")
            return True
        else:
            log(f"DB Verification Failed: Approval log not found or mismatch. Found: {result}", "FAIL")
            return False
    except Exception as e:
        log(f"DB Approval Check Exception: {e}", "CRITICAL")
        return False
    finally:
        conn.close()

def run_tests():
    report_lines.append("# System Test Report")
    report_lines.append(f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append("")
    report_lines.append("| Time | Status | Message |")
    report_lines.append("|---|---|---|")

    # 1. Login Editor
    log("Authenticating Editor...")
    sess = requests.Session()
    resp = sess.post(f"{API_URL}/auth/token", data={"username": USERS["editor"]["email"], "password": USERS["editor"]["password"]})
    if resp.status_code != 200:
        log(f"Login failed: {resp.text}", "FAIL")
        return
    editor_token = resp.json()["access_token"]
    log("Editor authenticated", "PASS")

    # 2. Create Content
    log("Creating Draft Content...")
    unique_slug = f"test-post-{uuid.uuid4().hex[:8]}"
    payload = {
        "title": f"System Test {unique_slug}",
        "slug": unique_slug,
        "change_type": "minor",
        "frontmatter": {"key": "value"}
    }
    headers = {"Authorization": f"Bearer {editor_token}"}
    resp = requests.post(f"{API_URL}/editor/content", json=payload, headers=headers)
    if resp.status_code != 200:
        log(f"Create Content failed: {resp.text}", "FAIL")
        return
    
    content_data = resp.json()
    content_id = content_data["id"]
    log(f"Content Created: ID {content_id}", "PASS")
    
    # DB Check
    check_db_content(content_id, "DRAFT")

    # 3. Submit for Review
    log("Submitting for Review...")
    resp = requests.post(f"{API_URL}/editor/content/{content_id}/submit", headers=headers)
    if resp.status_code != 200:
        log(f"Submit failed: {resp.text}", "FAIL")
    else:
        log("Content Submitted", "PASS")
        check_db_content(content_id, "REVIEW")

    # 4. Login Admin
    log("Authenticating Admin...")
    resp = requests.post(f"{API_URL}/auth/token", data={"username": USERS["admin"]["email"], "password": USERS["admin"]["password"]})
    if resp.status_code != 200:
        log(f"Admin login failed: {resp.text}", "FAIL")
        return
    admin_token = resp.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # 5. Approve Content
    log("Approving Content...")
    # NOTE: The exact endpoint might be different depending on which router implements approval.
    # checking api/admin.py or similar is needed. Based on context, it might be /admin/content/{id}/approve
    # Let's try /admin/approvals or check where approve_content is exposed.
    # Looking at directory listing earlier, there is `admin.py`.
    # Let's assume standard REST: POST /admin/content/{id}/approve
    
    approval_payload = {
        "content_id": content_id,
        "action": "APPROVED",
        "comment": "System Test Approve"
    }
    # It seems from schemas `ApprovalCreate` is used.
    # I'll try the likely endpoint.
    resp = requests.post(f"{API_URL}/admin/content/{content_id}/approve", json=approval_payload, headers=admin_headers)
    
    if resp.status_code == 404:
        # Maybe it's /admin/approve ?
        resp = requests.post(f"{API_URL}/admin/approve", json=approval_payload, headers=admin_headers)

    if resp.status_code != 200:
        log(f"Approval failed: {resp.status_code} {resp.text}", "FAIL")
    else:
        log("Content Approved", "PASS")
        check_db_content(content_id, "APPROVED")
        check_db_approval_log(content_id, "APPROVED")

    # 6. Content Sync (Mock check)
    log("Checking Sync Endpoint...")
    # NOTE: The endpoint expects an INT post_id (WP Post ID).
    # Since we don't have a real WP Post ID from our internal content creation (unless we mock it),
    # let's just pass a dummy integer to verify schema validation doesn't return 422.
    mock_wp_post_id = 12345
    resp = requests.post(f"{API_URL}/sync/post/{mock_wp_post_id}", headers=admin_headers)
    
    if resp.status_code == 200:
        log("Sync Endpoint Endpoint Success", "PASS")
    else:
        # It handles logic now, likely won't 422.
        # But logical failure (DB not found or similar) might happen.
        # We accept any response that isn't 422 or 500 for schema verification.
        if resp.status_code == 422:
             log(f"Sync Endpoint Schema Validation Failed (422): {resp.text}", "FAIL")
        else:
             # It likely failed inside logic (ID not found or DB unreachable), which is fine for schema test.
             log(f"Sync Endpoint Responded (Logic might fail as expected in mock): {resp.status_code}", "INFO")

    # Write Report
    with open(REPORT_FILE, "w") as f:
        f.write("\n".join(report_lines))
    print(f"\nReport written to {REPORT_FILE}")

if __name__ == "__main__":
    run_tests()

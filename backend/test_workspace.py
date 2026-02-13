import requests
import sys
import time

BASE_URL = "http://localhost:8000"

def login(email, password):
    try:
        response = requests.post(f"{BASE_URL}/auth/token", data={
            "username": email,
            "password": password
        })
        if response.status_code != 200:
            print(f"Failed to login: {response.text}")
            return None
        return response.json()["access_token"]
    except Exception as e:
        print(f"Login connection error: {e}")
        return None

def run_test():
    print("Waiting for server...")
    time.sleep(2)
    
    print("1. Logging in as Editor...")
    token = login("editor@company.com", "password123")
    if not token:
        sys.exit(1)
    
    headers = {"Authorization": f"Bearer {token}"}

    print("\n2. Checking Status (Should be 'not_found' or 'stopped')...")
    res = requests.get(f"{BASE_URL}/workspace/status", headers=headers)
    print(f"   Status Code: {res.status_code}")
    print(f"   Response: {res.json()}")

    print("\n3. Launching Workspace...")
    res = requests.post(f"{BASE_URL}/workspace/launch", headers=headers)
    if res.status_code != 200:
        print(f"   Failed to launch: {res.text}")
    else:
        print(f"   Launch Success: {res.json()}")

    print("\n4. Checking Status Again...")
    res = requests.get(f"{BASE_URL}/workspace/status", headers=headers)
    print(f"   Response: {res.json()}")
    
    # Optional: Stop it
    # print("\n5. Stopping Workspace...")
    # res = requests.post(f"{BASE_URL}/workspace/stop", headers=headers)
    # print(f"   Stop Response: {res.json()}")

if __name__ == "__main__":
    run_test()

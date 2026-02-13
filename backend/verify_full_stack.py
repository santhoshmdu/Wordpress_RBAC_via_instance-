import requests
import time
import sys

BASE_URL = "http://localhost/api" # Traefik-routed URL

def check_health():
    print("Checking Traefik/Backend Health...")
    for i in range(10):
        try:
            res = requests.get(f"{BASE_URL}/") # Should return message "RBAC Admin Console API"
            if res.status_code == 200:
                print("   Backend is UP and reachable via Traefik!")
                return True
        except requests.exceptions.ConnectionError:
            pass
        print(f"   Attempt {i+1}: Backend not ready...")
        time.sleep(2)
    return False

def login_and_launch():
    print("\n1. Login...")
    try:
        res = requests.post(f"{BASE_URL}/auth/token", data={"username": "editor@company.com", "password": "password123"})
        if res.status_code != 200:
            print(f"Failed to login: {res.text}")
            return None
        token = res.json()["access_token"]
        print("   Success.")
        return token
    except Exception as e:
        print(f"Login Error: {e}")
        return None

def test_workspace(token):
    headers = {"Authorization": f"Bearer {token}"}
    print("\n2. Launch Workspace via Traefik...")
    res = requests.post(f"{BASE_URL}/workspace/launch", headers=headers)
    if res.status_code != 200:
         print(f"   Failed to launch: {res.text}")
         return
    
    data = res.json()
    print(f"   Launched: {data}")
    wp_url = data['url']
    
    print(f"\n3. Verify Workspace Access ({wp_url})...")
    # Wait for WP container to actually start receiving traffic
    time.sleep(5) 
    
    for i in range(10):
        try:
            # Traefik routing check
            wp_res = requests.get(wp_url)
            if wp_res.status_code in [200, 301, 302]: # WP often redirects
                print(f"   Workspace is Reachable! Status: {wp_res.status_code}")
                return
            else:
                print(f"   Workspace returned {wp_res.status_code}...")
        except:
             print("   Connecting to workspace...")
        time.sleep(2)
        
    print("   Failed to reach workspace.")

if __name__ == "__main__":
    if check_health():
        token = login_and_launch()
        if token:
            test_workspace(token)

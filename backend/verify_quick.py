import requests
import time

BASE_URL = "http://localhost"

def test():
    print("1. Login (POST /auth/token)...")
    try:
        res = requests.post(f"{BASE_URL}/auth/token", data={"username": "editor@company.com", "password": "password123"})
        if res.status_code != 200:
            print(f"Login failed: {res.status_code} {res.text}")
            # Try /api/auth/token just in case my assumptions on Traefik stripping were wrong?
            # No, I know Traefik doesn't strip.
            return
        
        token = res.json()["access_token"]
        print(f"   Success. Token: {token[:10]}...")
        
        print("\n2. Launch (POST /workspace/launch)...")
        headers = {"Authorization": f"Bearer {token}"}
        res = requests.post(f"{BASE_URL}/workspace/launch", headers=headers)
        if res.status_code == 200:
            print(f"   Success! {res.json()}")
        else:
             print(f"   Failed: {res.status_code} {res.text}")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test()

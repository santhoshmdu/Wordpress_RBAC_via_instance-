import requests

BASE_URL = "http://localhost:8000"

def test_api():
    print("Testing Backend APIs...")
    
    # 1. Login
    try:
        res = requests.post(f"{BASE_URL}/token", data={"username": "admin@company.com", "password": "password123"})
        if res.status_code != 200:
            print(f"Login failed: {res.text}")
            return
        token = res.json()["access_token"]
        print("Login Successful.")
        
        headers = {"Authorization": f"Bearer {token}"}
        
        # 2. Get Me
        res = requests.get(f"{BASE_URL}/users/me", headers=headers)
        if res.status_code == 200:
            print(f"Get Me Successful: {res.json()['email']}")
        else:
            print(f"Get Me Failed: {res.text}")

        # 3. Get Roles
        res = requests.get(f"{BASE_URL}/roles", headers=headers)
        if res.status_code == 200:
            print(f"Get Roles Successful. Count: {len(res.json())}")
        else:
            print(f"Get Roles Failed: {res.text}")

        # 4. Content (Mock)
        res = requests.get(f"{BASE_URL}/posts", headers=headers)
        if res.status_code == 200:
            print(f"Get Posts Successful. Count: {len(res.json())}")
        else:
            print(f"Get Posts Failed: {res.text}")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_api()

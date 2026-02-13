"""
Test script for Editor workflow:
1. Login as editor
2. Provision workspace
3. Open WP Admin URL
"""
import requests

API_URL = "http://localhost:8090"

def test_editor_workflow():
    print("=" * 60)
    print("Testing Editor Content Flow")
    print("=" * 60)
    
    # 1. Login as editor
    print("\n1. Logging in as editor@example.com...")
    login_data = {
        "username": "editor@example.com",
        "password": "EditorPass123!"
    }
    
    try:
        response = requests.post(f"{API_URL}/auth/token", data=login_data)
        if response.status_code != 200:
            print(f"   ❌ Login failed: {response.text}")
            return
        
        token = response.json()["access_token"]
        user = response.json()["user"]
        print(f"   ✅ Login successful!")
        print(f"   User ID: {user['id']}")
        print(f"   Display Name: {user['display_name']}")
        print(f"   Roles: {[r['name'] for r in user.get('roles', [])]}")
        
        # Check privileges
        privileges = user.get('privileges', [])
        print(f"   Privileges: {len(privileges)} total")
        edit_privs = [p for p in privileges if 'EDIT' in p or 'CREATE' in p]
        print(f"   Edit/Create privileges: {edit_privs[:5]}...")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return
    
    # 2. Auto-provision workspace
    print("\n2. Auto-provisioning workspace...")
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.post(f"{API_URL}/workspace/auto-provision", headers=headers)
        if response.status_code != 200:
            print(f"   ❌ Provision failed: {response.text}")
            return
        
        result = response.json()
        print(f"   ✅ Workspace provisioned!")
        print(f"   Status: {result['status']}")
        print(f"   URL: {result['url']}")
        print(f"   Database: {result.get('db_name', 'N/A')}")
        print(f"   Is New: {result.get('is_new', 'N/A')}")
        
        workspace_url = result['url']
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return
    
    # 3. Get WP SSO token
    print("\n3. Getting WordPress SSO token...")
    try:
        response = requests.get(f"{API_URL}/auth/wp-session-token", headers=headers)
        if response.status_code != 200:
            print(f"   ❌ SSO token failed: {response.text}")
            return
        
        sso_token = response.json()["token"]
        print(f"   ✅ SSO token generated!")
        print(f"   Token (first 50 chars): {sso_token[:50]}...")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return
    
    # 4. Build WP Admin URL
    wp_admin_url = f"{workspace_url.rstrip('/')}/wp-admin/?rbac_sso={sso_token}"
    print("\n4. WordPress Admin URL:")
    print(f"   {wp_admin_url[:100]}...")
    
    # 5. Test the URL is accessible
    print("\n5. Testing WordPress accessibility...")
    try:
        # Just check the wp-login page responds
        test_url = f"{workspace_url.rstrip('/')}/wp-login.php"
        response = requests.head(test_url, allow_redirects=False, timeout=5)
        print(f"   Response Code: {response.status_code}")
        if response.status_code in [200, 302]:
            print(f"   ✅ WordPress is accessible!")
        else:
            print(f"   ⚠️ Unexpected response")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Editor User: {user['email']} ({user['id']})")
    print(f"Workspace URL: {workspace_url}")
    print(f"\nTo access WordPress as this editor:")
    print(f"1. Open: {wp_admin_url[:80]}...")
    print(f"\nOr login via React Admin:")
    print(f"1. Go to http://localhost:5173/login")
    print(f"2. Login as editor@example.com / password123")
    print(f"3. Click 'Open WP Admin'")

if __name__ == "__main__":
    test_editor_workflow()

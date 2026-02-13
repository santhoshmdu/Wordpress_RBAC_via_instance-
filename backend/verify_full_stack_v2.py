import requests
import time
import sys
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

BASE_URL = "http://localhost"

def check_health():
    logger.info("Checking Backend Health via Traefik...")
    for i in range(15):
        try:
            # Check a known Backend route: /admin (should be 401 or 200)
            # Frontend is at /, Backend at /admin, /auth, etc.
            res = requests.get(f"{BASE_URL}/admin/content") 
            if res.status_code in [401, 200]:
                logger.info(f"   Backend is UP! Route /admin returned {res.status_code}")
                return True
            else:
                 logger.warning(f"   /admin returned {res.status_code} (Expected 401/200)")
        except requests.exceptions.ConnectionError:
            pass
        logger.info(f"   Attempt {i+1}: Backend not ready...")
        time.sleep(2)
    return False

def login_and_launch():
    logger.info("\n1. Login...")
    try:
        # Auth router is usually /auth/token. So /api/auth/token
        # Update: My Traefik rule includes PathPrefix(`/auth`) too!
        # "traefik.http.routers.backend.rule=PathPrefix(`/api`) || PathPrefix(`/auth`) ... "
        # So I can hit http://localhost/auth/token direct?
        # Let's try http://localhost/auth/token
        
        login_url = "http://localhost/auth/token"
        res = requests.post(login_url, data={"username": "editor@company.com", "password": "password123"})
        if res.status_code != 200:
             # Try /api/auth/token just in case
             login_url = "http://localhost/api/auth/token"
             res = requests.post(login_url, data={"username": "editor@company.com", "password": "password123"})
        
        if res.status_code != 200:
            logger.error(f"Failed to login: {res.text}")
            return None
        
        token = res.json()["access_token"]
        logger.info("   Success.")
        return token
    except Exception as e:
        logger.error(f"Login Error: {e}")
        return None

def test_workspace(token):
    headers = {"Authorization": f"Bearer {token}"}
    logger.info("\n2. Launch Workspace via Traefik...")
    # Again, /workspace/launch or /api/workspace/launch? 
    # Rule: PathPrefix(`/workspace`)
    url = "http://localhost/workspace/launch" 
    
    res = requests.post(url, headers=headers)
    if res.status_code != 200:
         # Try /api
         url = "http://localhost/api/workspace/launch"
         res = requests.post(url, headers=headers)
    
    if res.status_code != 200:
         logger.error(f"   Failed to launch: {res.text}")
         return
    
    data = res.json()
    logger.info(f"   Launched: {data}")
    wp_url = data['url']
    
    logger.info(f"\n3. Verify Workspace Access ({wp_url})...")
    time.sleep(5) 
    
    for i in range(10):
        try:
            wp_res = requests.get(wp_url, allow_redirects=True)
            if wp_res.status_code in [200, 301, 302, 403]: # 403 if wp-admin without auth
                logger.info(f"   Workspace is Reachable! Status: {wp_res.status_code}")
                return
            else:
                logger.warning(f"   Workspace returned {wp_res.status_code}...")
        except Exception as e:
             logger.warning(f"   Connecting to workspace error: {e}")
        time.sleep(2)
        
    logger.error("   Failed to reach workspace.")

if __name__ == "__main__":
    if check_health():
        token = login_and_launch()
        if token:
            test_workspace(token)

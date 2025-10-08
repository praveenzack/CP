import requests
import json

def test_workspace_api():
    """Simple test of workspace API."""
    try:
        print("Testing workspace API endpoint...")
        
        # Test list workspaces
        resp = requests.get('http://127.0.0.1:5000/api/workspaces')
        print(f"Status Code: {resp.status_code}")
        
        if resp.status_code == 200:
            data = resp.json()
            print("✅ API call successful!")
            print(f"Response: {json.dumps(data, indent=2)}")
        else:
            print(f"❌ API call failed: {resp.text}")
            
    except Exception as e:
        print(f"❌ Connection error: {e}")

if __name__ == "__main__":
    test_workspace_api()
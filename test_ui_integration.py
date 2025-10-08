"""
Test the workspace selector UI functionality.
"""

import requests
import json

def test_workspace_selector_ui():
    """Test workspace selector UI endpoints."""
    base_url = 'http://127.0.0.1:5000'
    
    print("🧪 Testing Workspace Selector UI Integration...")
    
    # Test homepage loads
    print("\n1. Testing homepage accessibility...")
    try:
        response = requests.get(f'{base_url}/')
        if response.status_code == 200:
            print("   ✅ Homepage loads successfully")
            if 'workspaceStatus' in response.text:
                print("   ✅ Workspace status section found")
            if 'WorkspaceSelector' in response.text:
                print("   ✅ Workspace selector JS found")
        else:
            print(f"   ❌ Homepage failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Homepage error: {e}")
    
    # Test workspace API endpoints
    print("\n2. Testing workspace API endpoints...")
    
    # Test list workspaces
    try:
        response = requests.get(f'{base_url}/api/workspaces')
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ List workspaces: {data['count']} workspaces found")
        else:
            print(f"   ❌ List workspaces failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ List workspaces error: {e}")
    
    # Test current workspace
    try:
        response = requests.get(f'{base_url}/api/workspaces/current')
        if response.status_code == 200:
            data = response.json()
            if data['data']:
                print(f"   ✅ Current workspace: {data['data']['name']}")
            else:
                print("   ✅ No current workspace selected")
        else:
            print(f"   ❌ Current workspace failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Current workspace error: {e}")
    
    # Test workspace templates
    try:
        response = requests.get(f'{base_url}/api/workspaces/templates')
        if response.status_code == 200:
            data = response.json()
            templates = list(data['data'].keys())
            print(f"   ✅ Workspace templates: {templates}")
        else:
            print(f"   ❌ Workspace templates failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Workspace templates error: {e}")
    
    print("\n✅ Workspace Selector UI testing completed!")
    print("\nTo test the full UI:")
    print("1. Open http://127.0.0.1:5000 in your browser")
    print("2. Click the 'Workspace' button in the navigation")
    print("3. Select a workspace from the modal")
    print("4. Verify the workspace appears in the navigation")

if __name__ == "__main__":
    test_workspace_selector_ui()
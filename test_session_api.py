"""
Test session management features of workspace API.
"""

from app import create_app

def test_session_features():
    """Test workspace session management features."""
    print("🧪 Testing workspace session management...")
    
    app = create_app()
    
    with app.test_client() as client:
        # Test GET /api/workspaces/current (no selection)
        print("\n1. Testing GET /api/workspaces/current (no selection)")
        response = client.get('/api/workspaces/current')
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.get_json()
            print(f"   ✅ Current workspace: {data['data']}")
            print(f"   Message: {data['message']}")
        
        # Get available workspaces first
        response = client.get('/api/workspaces')
        workspaces = response.get_json()['data']
        if workspaces:
            workspace_id = workspaces[0]['id']
            
            # Test POST /api/workspaces/<id>/select
            print(f"\n2. Testing POST /api/workspaces/{workspace_id}/select")
            response = client.post(f'/api/workspaces/{workspace_id}/select')
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                data = response.get_json()
                print(f"   ✅ Selected workspace: {data['message']}")
                print(f"   Data: {data['data']}")
            
            # Test GET /api/workspaces/current (after selection)
            print("\n3. Testing GET /api/workspaces/current (after selection)")
            response = client.get('/api/workspaces/current')
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                data = response.get_json()
                print(f"   ✅ Current workspace: {data['data']['name']}")
                print(f"   Type: {data['data']['database_type']}")
        
        # Test update workspace
        print("\n4. Testing PUT /api/workspaces/{workspace_id} (update)")
        update_data = {"description": "Updated description via API test"}
        response = client.put(f'/api/workspaces/{workspace_id}', 
                             json=update_data,
                             content_type='application/json')
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.get_json()
            print(f"   ✅ Updated workspace description")
            print(f"   New description: {data['data']['description']}")
        
    print("\n✅ Session management testing completed!")

if __name__ == "__main__":
    test_session_features()
"""
Simplified test runner for workspace API verification.
"""

from app import create_app
from app.models.workspace import workspace_manager

def test_routes_directly():
    """Test workspace routes directly without running server."""
    print("🧪 Testing workspace data model and routes directly...")
    
    # Create Flask app
    app = create_app()
    
    with app.test_client() as client:
        # Test GET /api/workspaces
        print("\n1. Testing GET /api/workspaces")
        response = client.get('/api/workspaces')
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.get_json()
            print(f"   ✅ Found {data['count']} workspaces")
            for ws in data['data']:
                print(f"      - {ws['name']} ({ws['database_type']})")
        else:
            print(f"   ❌ Error: {response.get_data(as_text=True)}")
        
        # Test GET /api/workspaces/templates
        print("\n2. Testing GET /api/workspaces/templates")
        response = client.get('/api/workspaces/templates')
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.get_json()
            print(f"   ✅ Found templates: {list(data['data'].keys())}")
        else:
            print(f"   ❌ Error: {response.get_data(as_text=True)}")
        
        # Test POST /api/workspaces (create)
        print("\n3. Testing POST /api/workspaces (create workspace)")
        test_workspace = {
            "name": "API Test Workspace",
            "database_type": "postgresql",
            "connection_config": {
                "host": "test-host",
                "port": 5432,
                "database": "test_db",
                "username": "test_user",
                "password": "test_pass"
            },
            "description": "Created via API test"
        }
        
        response = client.post('/api/workspaces', 
                              json=test_workspace,
                              content_type='application/json')
        print(f"   Status: {response.status_code}")
        if response.status_code == 201:
            data = response.get_json()
            workspace_id = data['data']['id']
            print(f"   ✅ Created workspace with ID: {workspace_id}")
            
            # Test GET /api/workspaces/<id>
            print(f"\n4. Testing GET /api/workspaces/{workspace_id}")
            response = client.get(f'/api/workspaces/{workspace_id}')
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                data = response.get_json()
                print(f"   ✅ Retrieved workspace: {data['data']['name']}")
            else:
                print(f"   ❌ Error: {response.get_data(as_text=True)}")
            
            # Test POST /api/workspaces/<id>/test
            print(f"\n5. Testing POST /api/workspaces/{workspace_id}/test (connection test)")
            response = client.post(f'/api/workspaces/{workspace_id}/test')
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                data = response.get_json()
                test_result = data['data']
                print(f"   ✅ Connection test completed: {test_result['success']}")
                print(f"      Message: {test_result['message']}")
            else:
                print(f"   ❌ Error: {response.get_data(as_text=True)}")
            
            # Test DELETE /api/workspaces/<id>
            print(f"\n6. Testing DELETE /api/workspaces/{workspace_id}")
            response = client.delete(f'/api/workspaces/{workspace_id}')
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                data = response.get_json()
                print(f"   ✅ Deleted workspace: {data['message']}")
            else:
                print(f"   ❌ Error: {response.get_data(as_text=True)}")
            
        else:
            print(f"   ❌ Error creating workspace: {response.get_data(as_text=True)}")
    
    print("\n✅ Direct API testing completed!")

if __name__ == "__main__":
    test_routes_directly()
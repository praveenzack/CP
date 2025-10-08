"""
Test workspace configuration form functionality.
"""

import requests
import json

def test_workspace_config_ui():
    """Test workspace configuration UI integration."""
    print("🧪 Testing Workspace Configuration Form...")
    
    base_url = 'http://127.0.0.1:5000'
    
    # Test that the configuration modal is included in pages
    print("\n1. Testing homepage includes workspace config...")
    try:
        response = requests.get(f'{base_url}/')
        if response.status_code == 200:
            content = response.text
            if 'workspaceConfigModal' in content:
                print("   ✅ Workspace config modal found on homepage")
            else:
                print("   ❌ Workspace config modal not found on homepage")
            
            if 'WorkspaceConfig' in content:
                print("   ✅ WorkspaceConfig JavaScript class found")
            else:
                print("   ❌ WorkspaceConfig JavaScript class not found")
        else:
            print(f"   ❌ Homepage failed to load: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Homepage test error: {e}")
    
    # Test settings page
    print("\n2. Testing settings page includes workspace management...")
    try:
        response = requests.get(f'{base_url}/settings/')
        if response.status_code == 200:
            content = response.text
            if 'Workspace Management' in content:
                print("   ✅ Workspace management section found on settings page")
            else:
                print("   ❌ Workspace management section not found on settings page")
            
            if 'loadWorkspaceList' in content:
                print("   ✅ Workspace list JavaScript functions found")
            else:
                print("   ❌ Workspace list JavaScript functions not found")
        else:
            print(f"   ❌ Settings page failed to load: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Settings page test error: {e}")
    
    # Test workspace templates API
    print("\n3. Testing workspace templates API...")
    try:
        response = requests.get(f'{base_url}/api/workspaces/templates')
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                templates = list(data['data'].keys())
                print(f"   ✅ Templates API working: {templates}")
                
                # Check template structure
                for template_type in templates:
                    template = data['data'][template_type]
                    required_fields = ['name', 'database_type', 'connection_config']
                    
                    if all(field in template for field in required_fields):
                        print(f"   ✅ {template_type} template structure valid")
                    else:
                        print(f"   ❌ {template_type} template missing required fields")
            else:
                print("   ❌ Templates API returned success=false")
        else:
            print(f"   ❌ Templates API failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Templates API test error: {e}")
    
    # Test workspace creation with form data
    print("\n4. Testing workspace creation API with form-style data...")
    test_workspace = {
        "name": f"Config Form Test Workspace",
        "database_type": "postgresql",
        "connection_config": {
            "host": "test-config-host",
            "port": 5432,
            "database": "test_config_db",
            "username": "test_config_user",
            "password": "test_config_pass"
        },
        "description": "Test workspace created via configuration form test"
    }
    
    try:
        response = requests.post(f'{base_url}/api/workspaces', 
                               json=test_workspace,
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code == 201:
            data = response.json()
            if data['success']:
                workspace_id = data['data']['id']
                print(f"   ✅ Workspace created via form data: ID {workspace_id}")
                
                # Clean up by deleting the test workspace
                delete_response = requests.delete(f'{base_url}/api/workspaces/{workspace_id}')
                if delete_response.status_code == 200:
                    print(f"   ✅ Test workspace cleaned up")
                else:
                    print(f"   ⚠️ Failed to clean up test workspace: {delete_response.status_code}")
            else:
                print(f"   ❌ Workspace creation returned success=false: {data.get('error')}")
        else:
            print(f"   ❌ Workspace creation failed: {response.status_code}")
            print(f"       Response: {response.text[:200]}")
    except Exception as e:
        print(f"   ❌ Workspace creation test error: {e}")
    
    print("\n✅ Workspace Configuration Form testing completed!")
    print("\nTo test the full UI manually:")
    print("1. Open http://127.0.0.1:5000 in your browser")
    print("2. Click 'New Workspace' button in the quick actions")
    print("3. Fill out the form and test the connection")
    print("4. Save the workspace and verify it appears in the selector")
    print("5. Visit /settings to manage workspaces")

if __name__ == "__main__":
    test_workspace_config_ui()
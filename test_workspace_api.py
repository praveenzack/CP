"""
Test script for workspace CRUD API endpoints.

Tests all the workspace management API routes to ensure they work correctly.
"""

import requests
import json
import sys
from datetime import datetime

# Base URL for the Flask app
BASE_URL = 'http://127.0.0.1:5000'


class WorkspaceAPITester:
    """Test class for workspace API endpoints."""
    
    def __init__(self, base_url=BASE_URL):
        self.base_url = base_url
        self.session = requests.Session()
        self.test_workspace_id = None
    
    def print_separator(self, title):
        """Print a test section separator."""
        print(f"\n{'='*60}")
        print(f" {title}")
        print(f"{'='*60}")
    
    def make_request(self, method, endpoint, **kwargs):
        """Make HTTP request and return response."""
        url = f"{self.base_url}{endpoint}"
        try:
            response = self.session.request(method, url, **kwargs)
            return response
        except requests.exceptions.ConnectionError:
            print(f"❌ Cannot connect to {url}")
            print("   Make sure the Flask app is running: python run.py")
            return None
    
    def test_get_templates(self):
        """Test GET /api/workspaces/templates"""
        self.print_separator("Test: Get Workspace Templates")
        
        response = self.make_request('GET', '/api/workspaces/templates')
        if not response:
            return False
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Templates retrieved successfully")
            print(f"   Available templates: {list(data['data'].keys())}")
            return True
        else:
            print(f"❌ Failed to get templates: {response.text}")
            return False
    
    def test_list_workspaces(self):
        """Test GET /api/workspaces"""
        self.print_separator("Test: List Workspaces")
        
        response = self.make_request('GET', '/api/workspaces')
        if not response:
            return False
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Workspaces listed successfully")
            print(f"   Found {data['count']} workspaces")
            for workspace in data['data']:
                print(f"   - {workspace['name']} ({workspace['database_type']})")
            return True
        else:
            print(f"❌ Failed to list workspaces: {response.text}")
            return False
    
    def test_create_workspace(self):
        """Test POST /api/workspaces"""
        self.print_separator("Test: Create Workspace")
        
        test_workspace = {
            "name": f"Test Workspace {datetime.now().strftime('%H%M%S')}",
            "database_type": "postgresql",
            "connection_config": {
                "host": "test-host",
                "port": 5432,
                "database": "test_db",
                "username": "test_user",
                "password": "test_pass"
            },
            "description": "Test workspace created by API test"
        }
        
        response = self.make_request(
            'POST', '/api/workspaces',
            json=test_workspace,
            headers={'Content-Type': 'application/json'}
        )
        if not response:
            return False
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 201:
            data = response.json()
            self.test_workspace_id = data['data']['id']
            print(f"✅ Workspace created successfully")
            print(f"   ID: {self.test_workspace_id}")
            print(f"   Name: {data['data']['name']}")
            return True
        else:
            print(f"❌ Failed to create workspace: {response.text}")
            return False
    
    def test_get_workspace(self):
        """Test GET /api/workspaces/<id>"""
        if not self.test_workspace_id:
            print("❌ No test workspace ID available")
            return False
        
        self.print_separator("Test: Get Workspace by ID")
        
        response = self.make_request('GET', f'/api/workspaces/{self.test_workspace_id}')
        if not response:
            return False
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Workspace retrieved successfully")
            print(f"   Name: {data['data']['name']}")
            print(f"   Type: {data['data']['database_type']}")
            return True
        else:
            print(f"❌ Failed to get workspace: {response.text}")
            return False
    
    def test_update_workspace(self):
        """Test PUT /api/workspaces/<id>"""
        if not self.test_workspace_id:
            print("❌ No test workspace ID available")
            return False
        
        self.print_separator("Test: Update Workspace")
        
        update_data = {
            "description": "Updated test workspace description"
        }
        
        response = self.make_request(
            'PUT', f'/api/workspaces/{self.test_workspace_id}',
            json=update_data,
            headers={'Content-Type': 'application/json'}
        )
        if not response:
            return False
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Workspace updated successfully")
            print(f"   Description: {data['data']['description']}")
            return True
        else:
            print(f"❌ Failed to update workspace: {response.text}")
            return False
    
    def test_select_workspace(self):
        """Test POST /api/workspaces/<id>/select"""
        if not self.test_workspace_id:
            print("❌ No test workspace ID available")
            return False
        
        self.print_separator("Test: Select Workspace")
        
        response = self.make_request('POST', f'/api/workspaces/{self.test_workspace_id}/select')
        if not response:
            return False
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Workspace selected successfully")
            print(f"   Message: {data['message']}")
            return True
        else:
            print(f"❌ Failed to select workspace: {response.text}")
            return False
    
    def test_get_current_workspace(self):
        """Test GET /api/workspaces/current"""
        self.print_separator("Test: Get Current Workspace")
        
        response = self.make_request('GET', '/api/workspaces/current')
        if not response:
            return False
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Current workspace retrieved")
            if data['data']:
                print(f"   Current: {data['data']['name']} ({data['data']['database_type']})")
            else:
                print(f"   No workspace currently selected")
            return True
        else:
            print(f"❌ Failed to get current workspace: {response.text}")
            return False
    
    def test_connection_test(self):
        """Test POST /api/workspaces/<id>/test"""
        if not self.test_workspace_id:
            print("❌ No test workspace ID available")
            return False
        
        self.print_separator("Test: Test Workspace Connection")
        
        response = self.make_request('POST', f'/api/workspaces/{self.test_workspace_id}/test')
        if not response:
            return False
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            test_result = data['data']
            print(f"✅ Connection test completed")
            print(f"   Success: {test_result['success']}")
            print(f"   Message: {test_result['message']}")
            return True
        else:
            print(f"❌ Failed to test connection: {response.text}")
            return False
    
    def test_delete_workspace(self):
        """Test DELETE /api/workspaces/<id>"""
        if not self.test_workspace_id:
            print("❌ No test workspace ID available")
            return False
        
        self.print_separator("Test: Delete Workspace")
        
        response = self.make_request('DELETE', f'/api/workspaces/{self.test_workspace_id}')
        if not response:
            return False
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Workspace deleted successfully")
            print(f"   Message: {data['message']}")
            return True
        else:
            print(f"❌ Failed to delete workspace: {response.text}")
            return False
    
    def run_all_tests(self):
        """Run all API tests."""
        print("🧪 Starting Workspace API Tests")
        print(f"   Target: {self.base_url}")
        
        tests = [
            ('Get Templates', self.test_get_templates),
            ('List Workspaces', self.test_list_workspaces),
            ('Create Workspace', self.test_create_workspace),
            ('Get Workspace', self.test_get_workspace),
            ('Update Workspace', self.test_update_workspace),
            ('Select Workspace', self.test_select_workspace),
            ('Get Current Workspace', self.test_get_current_workspace),
            ('Test Connection', self.test_connection_test),
            ('Delete Workspace', self.test_delete_workspace),
        ]
        
        results = []
        for test_name, test_func in tests:
            try:
                success = test_func()
                results.append((test_name, success))
            except Exception as e:
                print(f"❌ Test '{test_name}' failed with exception: {e}")
                results.append((test_name, False))
        
        # Summary
        self.print_separator("Test Results Summary")
        passed = sum(1 for _, success in results if success)
        total = len(results)
        
        for test_name, success in results:
            status = "✅ PASS" if success else "❌ FAIL"
            print(f"   {test_name:<25} {status}")
        
        print(f"\nOverall: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 All tests passed!")
            return True
        else:
            print("⚠️ Some tests failed")
            return False


def main():
    """Main test runner."""
    tester = WorkspaceAPITester()
    success = tester.run_all_tests()
    
    if not success:
        sys.exit(1)


if __name__ == "__main__":
    main()
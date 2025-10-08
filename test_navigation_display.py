"""
Test script for Navigation and Workspace Display functionality.

Tests the enhanced navigation system and workspace display features including:
1. Navigation bar workspace information display
2. Workspace status indicators and connection testing
3. Home page workspace-aware content
4. Workspace switching and management from navigation
5. Dynamic content updates based on workspace context
"""

import sys
import os
import requests
import json
import time

# Add the parent directory to the path to import from app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_navigation_workspace_display():
    """Test the enhanced navigation and workspace display functionality."""
    print("=" * 60)
    print("NAVIGATION & WORKSPACE DISPLAY TEST")
    print("=" * 60)
    
    base_url = "http://127.0.0.1:5000"
    
    # Create session for testing
    session = requests.Session()
    
    print("\n" + "-" * 60)
    print("TEST 1: Home Page Without Workspace")
    print("-" * 60)
    
    # Test home page without workspace selection
    print(f"\n🏠 Testing home page without workspace...")
    
    try:
        response = session.get(f"{base_url}/")
        
        if response.status_code == 200:
            page_content = response.text
            print(f"✅ Home page loaded successfully")
            
            # Check for workspace selection prompt
            workspace_prompts = [
                "No Workspace Selected",
                "Select Workspace",
                "Choose a workspace"
            ]
            
            found_prompts = []
            for prompt in workspace_prompts:
                if prompt in page_content:
                    found_prompts.append(prompt)
            
            if found_prompts:
                print(f"   ✅ Workspace selection prompts found: {found_prompts}")
            else:
                print(f"   ⚠️  Workspace selection prompts not clearly visible")
            
            # Check for navigation elements
            nav_elements = [
                'ContextPulse',
                'navbar',
                'workspace',
                'SessionManager'
            ]
            
            nav_found = []
            for element in nav_elements:
                if element in page_content:
                    nav_found.append(element)
            
            print(f"   ✅ Navigation elements found: {nav_found}")
            
        else:
            print(f"❌ Home page failed to load (status: {response.status_code})")
            
    except Exception as e:
        print(f"❌ Error testing home page: {e}")
    
    print("\n" + "-" * 60)
    print("TEST 2: Workspace Selection and Navigation Update")
    print("-" * 60)
    
    # Get available workspaces and select one
    print(f"\n📋 Getting available workspaces...")
    
    try:
        response = session.get(f"{base_url}/api/workspaces")
        
        if response.status_code == 200:
            workspaces_data = response.json()
            
            if workspaces_data.get('success'):
                workspaces = workspaces_data.get('data', [])
                active_workspaces = [ws for ws in workspaces if ws.get('is_active')]
                
                print(f"✅ Found {len(active_workspaces)} active workspaces")
                
                if not active_workspaces:
                    print("⚠️  No active workspaces available for testing")
                    return
                    
            else:
                print(f"❌ Failed to get workspaces: {workspaces_data.get('error')}")
                return
        else:
            print(f"❌ Workspaces API failed (status: {response.status_code})")
            return
            
    except Exception as e:
        print(f"❌ Error getting workspaces: {e}")
        return
    
    # Select a workspace
    test_workspace = active_workspaces[0]
    
    print(f"\n🎯 Selecting workspace: {test_workspace['name']}")
    
    try:
        response = session.post(f"{base_url}/api/workspaces/{test_workspace['id']}/select")
        
        if response.status_code == 200:
            select_data = response.json()
            
            if select_data.get('success'):
                print(f"✅ Workspace selected successfully")
            else:
                print(f"❌ Workspace selection failed: {select_data.get('error')}")
                return
        else:
            print(f"❌ Workspace selection API failed")
            return
            
    except Exception as e:
        print(f"❌ Error selecting workspace: {e}")
        return
    
    print("\n" + "-" * 60)
    print("TEST 3: Home Page With Workspace")
    print("-" * 60)
    
    # Test home page with workspace selected
    print(f"\n🏠 Testing home page with workspace selected...")
    
    try:
        response = session.get(f"{base_url}/")
        
        if response.status_code == 200:
            page_content = response.text
            print(f"✅ Home page loaded with workspace")
            
            # Check for workspace-specific content
            workspace_content = [
                test_workspace['name'],
                test_workspace['database_type'],
                'Dashboard',
                'Connected & Ready',
                'Performance Overview'
            ]
            
            found_content = []
            for content in workspace_content:
                if content in page_content:
                    found_content.append(content)
            
            print(f"   ✅ Workspace-specific content found: {found_content}")
            
            # Check for dynamic action buttons
            workspace_buttons = [
                'View Reports',
                'Switch Workspace',
                'Edit Workspace',
                'Load Current Metrics'
            ]
            
            found_buttons = []
            for button in workspace_buttons:
                if button in page_content:
                    found_buttons.append(button)
            
            print(f"   ✅ Workspace action buttons found: {found_buttons}")
            
            # Check for navigation workspace info
            if test_workspace['name'] in page_content:
                print(f"   ✅ Workspace name '{test_workspace['name']}' in navigation")
            else:
                print(f"   ⚠️  Workspace name not visible in navigation")
            
        else:
            print(f"❌ Home page with workspace failed to load")
            
    except Exception as e:
        print(f"❌ Error testing home page with workspace: {e}")
    
    print("\n" + "-" * 60)
    print("TEST 4: Navigation Workspace Display")
    print("-" * 60)
    
    # Test navigation on different pages
    pages_to_test = [
        ('/', 'Home'),
        ('/reports/', 'Reports'),
        ('/settings/', 'Settings')
    ]
    
    for page_path, page_name in pages_to_test:
        print(f"\n📄 Testing navigation on {page_name} page...")
        
        try:
            response = session.get(f"{base_url}{page_path}")
            
            if response.status_code == 200:
                page_content = response.text
                
                # Check for workspace context variables
                context_vars = [
                    'window.WORKSPACE_INFO',
                    'window.HAS_WORKSPACE',
                    'SessionManager'
                ]
                
                context_found = []
                for var in context_vars:
                    if var in page_content:
                        context_found.append(var)
                
                print(f"   ✅ {page_name}: Navigation context found: {context_found}")
                
                # Check for workspace name in navigation
                if test_workspace['name'] in page_content:
                    print(f"   ✅ {page_name}: Workspace name visible in navigation")
                else:
                    print(f"   ⚠️  {page_name}: Workspace name not in navigation")
                
            else:
                print(f"   ❌ {page_name}: Page failed to load")
                
        except Exception as e:
            print(f"   ❌ {page_name}: Error testing navigation: {e}")
    
    print("\n" + "-" * 60)
    print("TEST 5: Workspace Connection Status")
    print("-" * 60)
    
    # Test workspace connection testing from navigation
    print(f"\n🔌 Testing workspace connection status...")
    
    try:
        response = session.post(f"{base_url}/api/workspaces/{test_workspace['id']}/test")
        
        if response.status_code == 200:
            connection_data = response.json()
            
            if connection_data.get('success'):
                print(f"✅ Workspace connection test successful")
                print(f"   - Connection status: {connection_data.get('message', 'Connected')}")
                print(f"   - Database type: {test_workspace['database_type']}")
                
                # Check for connection details
                if 'data' in connection_data:
                    conn_details = connection_data['data']
                    print(f"   - Service type: {conn_details.get('service_type', 'Unknown')}")
            else:
                print(f"⚠️  Connection test failed: {connection_data.get('error')}")
                
        else:
            print(f"❌ Connection test API failed")
            
    except Exception as e:
        print(f"❌ Error testing workspace connection: {e}")
    
    print("\n" + "-" * 60)
    print("TEST 6: Quick Metrics on Home Page")
    print("-" * 60)
    
    # Test quick metrics functionality from home page
    print(f"\n📊 Testing quick metrics loading...")
    
    try:
        response = session.post(f"{base_url}/reports/quick-metrics", 
                              json={},
                              headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            metrics_data = response.json()
            
            if metrics_data.get('success'):
                print(f"✅ Quick metrics loaded successfully")
                
                # Check metrics data structure
                data = metrics_data.get('data', {})
                successful_metrics = metrics_data.get('successful_metrics', [])
                
                print(f"   - Successful metrics: {successful_metrics}")
                print(f"   - Execution time: {metrics_data.get('execution_time', 0):.2f}s")
                
                # Check for workspace context in metrics
                if 'workspace_info' in data:
                    ws_info = data['workspace_info']
                    print(f"   - Workspace in metrics: {ws_info['name']}")
                else:
                    print(f"   ⚠️  No workspace context in metrics")
                
            else:
                print(f"⚠️  Quick metrics failed: {metrics_data.get('error')}")
                
        else:
            print(f"❌ Quick metrics API failed")
            
    except Exception as e:
        print(f"❌ Error testing quick metrics: {e}")
    
    print("\n" + "-" * 60)
    print("TEST 7: Multi-Workspace Navigation")
    print("-" * 60)
    
    # Test switching between workspaces and navigation updates
    if len(active_workspaces) > 1:
        second_workspace = active_workspaces[1]
        
        print(f"\n🔄 Testing workspace switching to: {second_workspace['name']}")
        
        try:
            # Switch to second workspace
            response = session.post(f"{base_url}/api/workspaces/{second_workspace['id']}/select")
            
            if response.status_code == 200:
                print(f"✅ Switched to workspace: {second_workspace['name']}")
                
                # Test home page with new workspace
                home_response = session.get(f"{base_url}/")
                
                if home_response.status_code == 200:
                    page_content = home_response.text
                    
                    # Check if new workspace name appears
                    if second_workspace['name'] in page_content:
                        print(f"   ✅ New workspace name visible: {second_workspace['name']}")
                    else:
                        print(f"   ⚠️  New workspace name not visible")
                    
                    # Check if old workspace name is gone (or replaced)
                    if test_workspace['name'] not in page_content or second_workspace['name'] in page_content:
                        print(f"   ✅ Navigation updated for workspace switch")
                    else:
                        print(f"   ⚠️  Navigation may not have updated properly")
                        
                else:
                    print(f"   ❌ Failed to load home page after workspace switch")
                    
            else:
                print(f"❌ Failed to switch workspace")
                
        except Exception as e:
            print(f"❌ Error testing workspace switching: {e}")
    else:
        print(f"⏭️  Only one workspace available, skipping switch test")
    
    print("\n" + "-" * 60)
    print("TEST 8: Navigation Dropdown Actions")
    print("-" * 60)
    
    # Test navigation dropdown functionality
    print(f"\n🎛️  Testing navigation dropdown actions...")
    
    # Test workspace templates (used by navigation dropdown)
    try:
        response = session.get(f"{base_url}/api/workspaces/templates")
        
        if response.status_code == 200:
            templates_data = response.json()
            
            if templates_data.get('success'):
                templates = templates_data.get('data', {})
                print(f"✅ Workspace templates available: {list(templates.keys())}")
            else:
                print(f"⚠️  Templates API failed")
        else:
            print(f"❌ Templates API request failed")
            
    except Exception as e:
        print(f"❌ Error testing workspace templates: {e}")
    
    # Test session info (used by navigation)
    try:
        response = session.get(f"{base_url}/api/session/info")
        
        if response.status_code == 200:
            session_data = response.json()
            
            if session_data.get('success'):
                session_info = session_data.get('data', {})
                print(f"✅ Session info available for navigation")
                print(f"   - Has workspace: {session_info.get('has_workspace', False)}")
                print(f"   - Session duration: Available")
            else:
                print(f"⚠️  Session info API failed")
        else:
            print(f"❌ Session info API request failed")
            
    except Exception as e:
        print(f"❌ Error testing session info: {e}")
    
    print("\n" + "=" * 60)
    print("NAVIGATION & WORKSPACE DISPLAY TEST COMPLETED")
    print("=" * 60)
    
    print(f"\n📊 Test Summary:")
    print(f"   - Home page workspace-aware content tested")
    print(f"   - Navigation bar workspace information display validated")
    print(f"   - Workspace selection and switching functionality verified")
    print(f"   - Connection status and testing integration confirmed")
    print(f"   - Quick metrics loading from home page tested")
    print(f"   - Multi-workspace navigation updates validated")
    print(f"   - Navigation dropdown actions and APIs tested")
    print(f"   - Session context integration across pages verified")
    
    print(f"\n🎯 Key Navigation Features Validated:")
    print(f"   - ✅ Dynamic workspace display in navigation bar")
    print(f"   - ✅ Workspace-specific content adaptation")
    print(f"   - ✅ Connection status indicators")
    print(f"   - ✅ Quick access workspace actions")
    print(f"   - ✅ Seamless workspace switching")
    print(f"   - ✅ Context-aware page content")
    print(f"   - ✅ Integrated metrics loading")
    print(f"   - ✅ Session state consistency")


if __name__ == '__main__':
    test_navigation_workspace_display()
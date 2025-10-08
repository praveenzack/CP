"""
Test script for workspace-aware reports functionality.

Tests the integration of workspace context into the reports system,
including workspace selection requirements and database service factory usage.
"""

import sys
import os
import requests
import json
import time

# Add the parent directory to the path to import from app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_reports_workspace_integration():
    """Test the workspace-aware reports functionality."""
    print("=" * 60)
    print("WORKSPACE-AWARE REPORTS TEST")
    print("=" * 60)
    
    base_url = "http://127.0.0.1:5000"
    
    print("\n" + "-" * 60)
    print("TEST 1: Reports Page Access")
    print("-" * 60)
    
    # Test reports page without workspace (should show workspace selection prompt)
    print(f"\n🔍 Testing reports page access without workspace selection...")
    
    try:
        response = requests.get(f"{base_url}/reports/")
        
        if response.status_code == 200:
            print(f"✅ Reports page loaded successfully (status: {response.status_code})")
            
            # Check if page contains workspace selection prompt
            if "No Workspace Selected" in response.text:
                print(f"✅ Workspace selection prompt found on page")
            elif "workspace_info" in response.text.lower():
                print(f"📋 Page may have workspace info (check manually)")
            else:
                print(f"⚠️  Workspace selection prompt not clearly found")
                
        else:
            print(f"❌ Reports page failed to load (status: {response.status_code})")
            print(f"Response: {response.text[:200]}...")
            
    except Exception as e:
        print(f"❌ Error accessing reports page: {e}")
    
    print("\n" + "-" * 60)
    print("TEST 2: API Calls Without Workspace")
    print("-" * 60)
    
    # Test API endpoints without workspace selection
    api_endpoints = [
        ("/reports/quick-metrics", "POST", "Quick Metrics"),
        ("/reports/analyze", "POST", "Analysis"),
        ("/reports/table-analysis", "POST", "Table Analysis"),
        ("/reports/debug-table-analysis", "GET", "Debug Table Analysis")
    ]
    
    session = requests.Session()
    
    for endpoint, method, name in api_endpoints:
        print(f"\n🔍 Testing {name} without workspace selection...")
        
        try:
            if method == "POST":
                response = session.post(f"{base_url}{endpoint}", 
                                      json={"test": "workspace_required"},
                                      headers={"Content-Type": "application/json"})
            else:
                response = session.get(f"{base_url}{endpoint}")
            
            if response.status_code == 400:
                data = response.json()
                if data.get("workspace_required"):
                    print(f"✅ {name} correctly requires workspace selection")
                    print(f"   Error: {data.get('error', 'No error message')}")
                else:
                    print(f"⚠️  {name} returned 400 but not for workspace requirement")
            elif response.status_code == 500:
                data = response.json()
                if "workspace" in data.get("error", "").lower():
                    print(f"✅ {name} correctly fails without workspace")
                    print(f"   Error: {data.get('error', 'No error message')}")
                else:
                    print(f"⚠️  {name} failed but not clearly due to workspace issue")
            else:
                print(f"⚠️  {name} unexpected response (status: {response.status_code})")
                
        except Exception as e:
            print(f"❌ Error testing {name}: {e}")
    
    print("\n" + "-" * 60)
    print("TEST 3: Workspace Selection and Reports")
    print("-" * 60)
    
    # Get available workspaces
    print(f"\n📋 Getting available workspaces...")
    
    try:
        response = session.get(f"{base_url}/api/workspaces")
        
        if response.status_code == 200:
            response_data = response.json()
            
            if response_data.get('success') and 'data' in response_data:
                workspaces = response_data['data']
            else:
                workspaces = response_data  # Fallback for direct array response
            
            active_workspaces = [ws for ws in workspaces if ws.get('is_active')]
            
            print(f"✅ Found {len(workspaces)} workspaces ({len(active_workspaces)} active)")
            
            for ws in active_workspaces[:3]:  # Test first 3 active workspaces
                print(f"   - ID {ws['id']}: {ws['name']} ({ws['database_type']})")
        else:
            print(f"❌ Failed to get workspaces (status: {response.status_code})")
            return
            
    except Exception as e:
        print(f"❌ Error getting workspaces: {e}")
        return
    
    if not active_workspaces:
        print("❌ No active workspaces found for testing!")
        return
    
    # Test with workspace selection
    test_workspace = active_workspaces[0]
    
    print(f"\n🎯 Testing with workspace: {test_workspace['name']} (ID: {test_workspace['id']})")
    
    # Select workspace
    try:
        select_response = session.post(f"{base_url}/api/workspaces/{test_workspace['id']}/select")
        
        if select_response.status_code == 200:
            print(f"✅ Workspace selected successfully")
            
            # Verify session has workspace
            session_check = session.get(f"{base_url}/api/session/workspace")
            if session_check.status_code == 200:
                session_data = session_check.json()
                if session_data.get('workspace_id') == test_workspace['id']:
                    print(f"✅ Session workspace verified: {session_data.get('workspace_name')}")
                else:
                    print(f"⚠️  Session workspace mismatch")
            else:
                print(f"⚠️  Could not verify session workspace")
                
        else:
            print(f"❌ Failed to select workspace (status: {select_response.status_code})")
            return
            
    except Exception as e:
        print(f"❌ Error selecting workspace: {e}")
        return
    
    print("\n" + "-" * 60)
    print("TEST 4: Reports Page With Workspace")
    print("-" * 60)
    
    # Test reports page with workspace
    print(f"\n🔍 Testing reports page with workspace selected...")
    
    try:
        response = session.get(f"{base_url}/reports/")
        
        if response.status_code == 200:
            print(f"✅ Reports page loaded with workspace")
            
            # Check for workspace-specific content
            workspace_indicators = [
                test_workspace['name'],
                test_workspace['database_type'],
                "Live Statistics",
                "AI Performance Analysis"
            ]
            
            found_indicators = []
            for indicator in workspace_indicators:
                if indicator in response.text:
                    found_indicators.append(indicator)
            
            print(f"✅ Found workspace indicators: {found_indicators}")
            
            if "No Workspace Selected" in response.text:
                print(f"⚠️  Still showing workspace selection prompt")
            else:
                print(f"✅ Workspace selection prompt correctly hidden")
                
        else:
            print(f"❌ Reports page failed with workspace (status: {response.status_code})")
            
    except Exception as e:
        print(f"❌ Error accessing reports page with workspace: {e}")
    
    print("\n" + "-" * 60)
    print("TEST 5: API Calls With Workspace")
    print("-" * 60)
    
    # Test API endpoints with workspace selection
    for endpoint, method, name in api_endpoints:
        print(f"\n🔍 Testing {name} with workspace selected...")
        
        try:
            if method == "POST":
                if name == "Analysis":
                    payload = {"question": f"What is the status of my {test_workspace['name']} database?"}
                else:
                    payload = {}
                
                response = session.post(f"{base_url}{endpoint}", 
                                      json=payload,
                                      headers={"Content-Type": "application/json"})
            else:
                response = session.get(f"{base_url}{endpoint}")
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get("success"):
                    print(f"✅ {name} successful with workspace")
                    
                    # Check for workspace context in response
                    workspace_context_found = False
                    
                    if data.get("workspace_info"):
                        ws_info = data["workspace_info"]
                        if ws_info.get("name") == test_workspace["name"]:
                            print(f"   ✅ Workspace context: {ws_info['name']} ({ws_info['database_type']})")
                            workspace_context_found = True
                    
                    # Check in nested data
                    if not workspace_context_found and "data" in data:
                        if isinstance(data["data"], dict) and data["data"].get("workspace_info"):
                            ws_info = data["data"]["workspace_info"]
                            if ws_info.get("name") == test_workspace["name"]:
                                print(f"   ✅ Workspace context in data: {ws_info['name']}")
                                workspace_context_found = True
                    
                    if not workspace_context_found:
                        print(f"   ⚠️  No workspace context found in response")
                        
                    # Check execution time
                    exec_time = data.get("execution_time")
                    if exec_time:
                        print(f"   ⏱️  Execution time: {exec_time:.2f}s")
                        
                else:
                    print(f"⚠️  {name} returned success=false: {data.get('error', 'No error message')}")
                    
            else:
                print(f"❌ {name} failed (status: {response.status_code})")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data.get('error', 'No error message')}")
                except:
                    print(f"   Response: {response.text[:200]}...")
                    
        except Exception as e:
            print(f"❌ Error testing {name} with workspace: {e}")
        
        # Small delay between tests
        time.sleep(0.5)
    
    print("\n" + "-" * 60)
    print("TEST 6: Multiple Workspace Switching")
    print("-" * 60)
    
    # Test switching between workspaces
    if len(active_workspaces) > 1:
        second_workspace = active_workspaces[1]
        
        print(f"\n🔄 Testing workspace switching to: {second_workspace['name']}")
        
        try:
            # Switch to second workspace
            switch_response = session.post(f"{base_url}/api/workspaces/{second_workspace['id']}/select")
            
            if switch_response.status_code == 200:
                print(f"✅ Switched to workspace: {second_workspace['name']}")
                
                # Test quick metrics with new workspace
                metrics_response = session.post(f"{base_url}/reports/quick-metrics", json={})
                
                if metrics_response.status_code == 200:
                    metrics_data = metrics_response.json()
                    
                    if metrics_data.get("success"):
                        ws_info = metrics_data.get("workspace_info")
                        if ws_info and ws_info.get("name") == second_workspace["name"]:
                            print(f"✅ Quick metrics working with switched workspace: {ws_info['name']}")
                        else:
                            print(f"⚠️  Workspace context issue after switch")
                    else:
                        print(f"⚠️  Quick metrics failed after workspace switch")
                else:
                    print(f"❌ Quick metrics API failed after switch")
                    
            else:
                print(f"❌ Failed to switch workspace")
                
        except Exception as e:
            print(f"❌ Error testing workspace switching: {e}")
    else:
        print(f"⏭️  Only one active workspace available, skipping switch test")
    
    print("\n" + "=" * 60)
    print("WORKSPACE-AWARE REPORTS TEST COMPLETED")
    print("=" * 60)
    
    print(f"\n📊 Test Summary:")
    print(f"   - Reports page tested with and without workspace selection")
    print(f"   - API endpoints tested for workspace requirement enforcement")
    print(f"   - Workspace selection and session management verified")
    print(f"   - Workspace context propagation in responses checked")
    print(f"   - Multiple workspace switching functionality tested")
    
    print(f"\n💡 Next Steps:")
    print(f"   - Check reports page UI manually for workspace-specific content")
    print(f"   - Verify database service factory is working correctly")
    print(f"   - Test with different database types (PostgreSQL vs Oracle)")
    print(f"   - Validate Claude AI analysis with workspace context")


if __name__ == '__main__':
    test_reports_workspace_integration()
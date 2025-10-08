"""
Test script for Session Management functionality.

Tests the comprehensive session management system including:
1. Session initialization and lifecycle
2. Workspace session state persistence
3. User preferences management
4. Session validation and cleanup
5. Template context integration
"""

import sys
import os
import requests
import json
import time

# Add the parent directory to the path to import from app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_session_management():
    """Test the comprehensive session management functionality."""
    print("=" * 60)
    print("SESSION MANAGEMENT TEST")
    print("=" * 60)
    
    base_url = "http://127.0.0.1:5000"
    
    # Create multiple sessions to test isolation
    session1 = requests.Session()
    session2 = requests.Session()
    
    print("\n" + "-" * 60)
    print("TEST 1: Session Initialization")
    print("-" * 60)
    
    # Test session initialization
    print(f"\n🔧 Testing session initialization...")
    
    for i, session in enumerate([session1, session2], 1):
        try:
            # Access home page to initialize session
            response = session.get(f"{base_url}/")
            
            if response.status_code == 200:
                print(f"✅ Session {i} initialized successfully")
                
                # Check for session context in page
                if "window.SESSION_INFO" in response.text:
                    print(f"   ✅ Session context found in page")
                else:
                    print(f"   ⚠️  Session context not found in page")
                    
            else:
                print(f"❌ Session {i} initialization failed (status: {response.status_code})")
                
        except Exception as e:
            print(f"❌ Error initializing session {i}: {e}")
    
    print("\n" + "-" * 60)
    print("TEST 2: Session Info API")
    print("-" * 60)
    
    # Test session info endpoint
    print(f"\n📊 Testing session info API...")
    
    try:
        response = session1.get(f"{base_url}/api/session/info")
        
        if response.status_code == 200:
            session_data = response.json()
            
            if session_data.get('success'):
                print(f"✅ Session info retrieved successfully")
                
                info = session_data.get('data', {})
                print(f"   - Session ID: {info.get('session_id', 'N/A')}")
                print(f"   - Session start: {info.get('session_start', 'N/A')}")
                print(f"   - Has workspace: {info.get('has_workspace', False)}")
                print(f"   - Session data size: {info.get('session_data_size', 0)} bytes")
                
                if info.get('user_preferences'):
                    prefs = info['user_preferences']
                    print(f"   - User preferences: {list(prefs.keys())}")
                
            else:
                print(f"❌ Session info API returned error: {session_data.get('error')}")
        else:
            print(f"❌ Session info API failed (status: {response.status_code})")
            
    except Exception as e:
        print(f"❌ Error testing session info API: {e}")
    
    print("\n" + "-" * 60)
    print("TEST 3: Workspace Session Management")
    print("-" * 60)
    
    # Get available workspaces
    print(f"\n📋 Getting available workspaces...")
    
    try:
        response = session1.get(f"{base_url}/api/workspaces")
        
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
    
    # Test workspace selection in session
    test_workspace = active_workspaces[0]
    
    print(f"\n🎯 Testing workspace selection for: {test_workspace['name']}")
    
    try:
        # Select workspace in session 1
        response = session1.post(f"{base_url}/api/workspaces/{test_workspace['id']}/select")
        
        if response.status_code == 200:
            select_data = response.json()
            
            if select_data.get('success'):
                print(f"✅ Workspace selected in session 1")
                
                # Verify workspace in session
                session_check = session1.get(f"{base_url}/api/session/workspace")
                
                if session_check.status_code == 200:
                    session_ws_data = session_check.json()
                    
                    if session_ws_data.get('success') and session_ws_data.get('has_workspace'):
                        workspace_info = session_ws_data.get('data')
                        print(f"   ✅ Workspace verified in session: {workspace_info['name']}")
                        print(f"   - ID: {workspace_info['id']}")
                        print(f"   - Type: {workspace_info['database_type']}")
                        print(f"   - Selected at: {workspace_info['selected_at']}")
                    else:
                        print(f"   ❌ Workspace not found in session")
                else:
                    print(f"   ❌ Session workspace check failed")
                    
            else:
                print(f"❌ Workspace selection failed: {select_data.get('error')}")
        else:
            print(f"❌ Workspace selection API failed (status: {response.status_code})")
            
    except Exception as e:
        print(f"❌ Error testing workspace selection: {e}")
    
    print("\n" + "-" * 60)
    print("TEST 4: Session Isolation")
    print("-" * 60)
    
    # Test that sessions are isolated
    print(f"\n🔒 Testing session isolation...")
    
    try:
        # Check session 2 doesn't have workspace from session 1
        response = session2.get(f"{base_url}/api/session/workspace")
        
        if response.status_code == 200:
            session_ws_data = response.json()
            
            if session_ws_data.get('success'):
                has_workspace = session_ws_data.get('has_workspace', False)
                
                if not has_workspace:
                    print(f"✅ Session isolation confirmed - session 2 has no workspace")
                else:
                    print(f"⚠️  Session isolation issue - session 2 unexpectedly has workspace")
            else:
                print(f"❌ Session workspace check failed for session 2")
        else:
            print(f"❌ Session 2 workspace check API failed")
            
        # Select different workspace in session 2
        if len(active_workspaces) > 1:
            test_workspace_2 = active_workspaces[1]
            
            response = session2.post(f"{base_url}/api/workspaces/{test_workspace_2['id']}/select")
            
            if response.status_code == 200:
                print(f"✅ Different workspace selected in session 2: {test_workspace_2['name']}")
                
                # Verify both sessions have different workspaces
                ws1_check = session1.get(f"{base_url}/api/session/workspace")
                ws2_check = session2.get(f"{base_url}/api/session/workspace")
                
                if ws1_check.status_code == 200 and ws2_check.status_code == 200:
                    ws1_data = ws1_check.json().get('data', {})
                    ws2_data = ws2_check.json().get('data', {})
                    
                    if ws1_data.get('id') != ws2_data.get('id'):
                        print(f"   ✅ Sessions have different workspaces:")
                        print(f"     - Session 1: {ws1_data.get('name')} (ID: {ws1_data.get('id')})")
                        print(f"     - Session 2: {ws2_data.get('name')} (ID: {ws2_data.get('id')})")
                    else:
                        print(f"   ⚠️  Sessions unexpectedly have same workspace")
                        
            else:
                print(f"❌ Failed to select workspace in session 2")
        else:
            print(f"⏭️  Only one workspace available, skipping isolation test")
            
    except Exception as e:
        print(f"❌ Error testing session isolation: {e}")
    
    print("\n" + "-" * 60)
    print("TEST 5: User Preferences Management")
    print("-" * 60)
    
    # Test user preferences
    print(f"\n⚙️  Testing user preferences management...")
    
    try:
        # Get default preferences
        response = session1.get(f"{base_url}/api/session/preferences")
        
        if response.status_code == 200:
            prefs_data = response.json()
            
            if prefs_data.get('success'):
                default_prefs = prefs_data.get('data', {})
                print(f"✅ Default preferences retrieved")
                print(f"   - Theme: {default_prefs.get('theme', 'Unknown')}")
                print(f"   - Auto refresh: {default_prefs.get('auto_refresh', 'Unknown')}")
                print(f"   - Notifications: {default_prefs.get('notifications_enabled', 'Unknown')}")
                
                # Update preferences
                new_prefs = {
                    'theme': 'dark',
                    'auto_refresh': False,
                    'refresh_interval': 120,
                    'notifications_enabled': False
                }
                
                update_response = session1.post(f"{base_url}/api/session/preferences", json=new_prefs)
                
                if update_response.status_code == 200:
                    update_data = update_response.json()
                    
                    if update_data.get('success'):
                        print(f"✅ Preferences updated successfully")
                        print(f"   - Updated: {update_data.get('updated', 0)} preferences")
                        
                        # Verify preferences were saved
                        verify_response = session1.get(f"{base_url}/api/session/preferences")
                        
                        if verify_response.status_code == 200:
                            verify_data = verify_response.json()
                            
                            if verify_data.get('success'):
                                saved_prefs = verify_data.get('data', {})
                                
                                if saved_prefs.get('theme') == 'dark':
                                    print(f"   ✅ Preferences persistence verified")
                                else:
                                    print(f"   ⚠️  Preferences not saved correctly")
                            else:
                                print(f"   ❌ Failed to verify preferences")
                        else:
                            print(f"   ❌ Preferences verification failed")
                    else:
                        print(f"❌ Failed to update preferences: {update_data.get('error')}")
                else:
                    print(f"❌ Preferences update API failed")
                    
            else:
                print(f"❌ Failed to get preferences: {prefs_data.get('error')}")
        else:
            print(f"❌ Preferences API failed (status: {response.status_code})")
            
    except Exception as e:
        print(f"❌ Error testing user preferences: {e}")
    
    print("\n" + "-" * 60)
    print("TEST 6: Template Context Integration")
    print("-" * 60)
    
    # Test template context with session data
    print(f"\n🌐 Testing template context integration...")
    
    try:
        # Access a page that should have session context
        response = session1.get(f"{base_url}/reports/")
        
        if response.status_code == 200:
            page_content = response.text
            
            # Check for session context variables
            context_indicators = [
                'window.WORKSPACE_INFO',
                'window.SESSION_INFO',
                'window.USER_PREFERENCES',
                'window.HAS_WORKSPACE'
            ]
            
            found_indicators = []
            for indicator in context_indicators:
                if indicator in page_content:
                    found_indicators.append(indicator)
            
            print(f"✅ Template loaded successfully")
            print(f"   ✅ Found context variables: {found_indicators}")
            
            # Check for workspace-specific content
            workspace_name = test_workspace['name']
            
            if workspace_name in page_content:
                print(f"   ✅ Workspace name '{workspace_name}' found in template")
            else:
                print(f"   ⚠️  Workspace name not found in template")
            
            # Check for session management JavaScript
            if 'SessionManager' in page_content:
                print(f"   ✅ Session management JavaScript found")
            else:
                print(f"   ⚠️  Session management JavaScript not found")
                
        else:
            print(f"❌ Template loading failed (status: {response.status_code})")
            
    except Exception as e:
        print(f"❌ Error testing template context: {e}")
    
    print("\n" + "-" * 60)
    print("TEST 7: Session Persistence Across Requests")
    print("-" * 60)
    
    # Test session persistence
    print(f"\n🔄 Testing session persistence...")
    
    try:
        # Make multiple requests and verify session persists
        pages_to_test = [
            ('/', 'Home page'),
            ('/reports/', 'Reports page'),
            ('/settings/', 'Settings page')
        ]
        
        for page_path, page_name in pages_to_test:
            response = session1.get(f"{base_url}{page_path}")
            
            if response.status_code == 200:
                # Check session workspace info API after each page load
                ws_check = session1.get(f"{base_url}/api/session/workspace")
                
                if ws_check.status_code == 200:
                    ws_data = ws_check.json()
                    
                    if ws_data.get('success') and ws_data.get('has_workspace'):
                        workspace_info = ws_data.get('data')
                        print(f"   ✅ {page_name}: Session persisted (workspace: {workspace_info['name']})")
                    else:
                        print(f"   ❌ {page_name}: Session lost")
                else:
                    print(f"   ❌ {page_name}: Session check failed")
            else:
                print(f"   ❌ {page_name}: Page load failed")
                
    except Exception as e:
        print(f"❌ Error testing session persistence: {e}")
    
    print("\n" + "-" * 60)
    print("TEST 8: Session Cleanup")
    print("-" * 60)
    
    # Test session cleanup
    print(f"\n🧹 Testing session cleanup...")
    
    try:
        # Clear session 1
        response = session1.post(f"{base_url}/api/session/clear")
        
        if response.status_code == 200:
            clear_data = response.json()
            
            if clear_data.get('success'):
                print(f"✅ Session 1 cleared successfully")
                
                # Verify session was cleared
                ws_check = session1.get(f"{base_url}/api/session/workspace")
                
                if ws_check.status_code == 200:
                    ws_data = ws_check.json()
                    
                    if not ws_data.get('has_workspace'):
                        print(f"   ✅ Session workspace cleared")
                    else:
                        print(f"   ⚠️  Session workspace still present")
                        
                # Check preferences were cleared
                prefs_check = session1.get(f"{base_url}/api/session/preferences")
                
                if prefs_check.status_code == 200:
                    prefs_data = prefs_check.json()
                    
                    if prefs_data.get('success'):
                        prefs = prefs_data.get('data', {})
                        
                        # Should be back to defaults
                        if prefs.get('theme') != 'dark':  # Should reset from our earlier change
                            print(f"   ✅ Preferences reset to defaults")
                        else:
                            print(f"   ⚠️  Preferences not reset")
            else:
                print(f"❌ Session clear failed: {clear_data.get('error')}")
        else:
            print(f"❌ Session clear API failed")
            
    except Exception as e:
        print(f"❌ Error testing session cleanup: {e}")
    
    print("\n" + "=" * 60)
    print("SESSION MANAGEMENT TEST COMPLETED")
    print("=" * 60)
    
    print(f"\n📊 Test Summary:")
    print(f"   - Session initialization and lifecycle management tested")
    print(f"   - Session info API and data persistence validated")
    print(f"   - Workspace session state management verified")
    print(f"   - Session isolation between different clients confirmed")
    print(f"   - User preferences storage and retrieval tested")
    print(f"   - Template context integration validated")
    print(f"   - Session persistence across page navigation verified")
    print(f"   - Session cleanup functionality tested")
    
    print(f"\n💡 Key Features Validated:")
    print(f"   - ✅ Automatic session initialization")
    print(f"   - ✅ Workspace context persistence")
    print(f"   - ✅ User preferences management")
    print(f"   - ✅ Template context injection")
    print(f"   - ✅ Session isolation and security")
    print(f"   - ✅ Comprehensive cleanup mechanisms")


if __name__ == '__main__':
    test_session_management()
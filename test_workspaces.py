"""
Test workspace database connections.
"""

from app.models.workspace import workspace_manager

def test_workspace_connections():
    """Test all workspace connections."""
    workspaces = workspace_manager.list_workspaces()
    
    print(f"Testing {len(workspaces)} workspaces...")
    
    for workspace_data in workspaces:
        workspace_config = workspace_manager.get_workspace(workspace_data['id'])
        if workspace_config:
            print(f"\n--- Testing: {workspace_config.name} ({workspace_config.database_type.value}) ---")
            result = workspace_manager.test_connection(workspace_config)
            
            if result['success']:
                print(f"✓ {result['message']}")
            else:
                print(f"✗ {result['message']}")


if __name__ == "__main__":
    test_workspace_connections()
"""
Initialize default workspaces for ContextPulse.

This script creates some sample workspace configurations for development and testing.
"""

import os
from app.models.workspace import (
    workspace_manager, 
    create_postgresql_workspace, 
    create_oracle_workspace
)


def init_default_workspaces():
    """Initialize default workspace configurations."""
    
    # Check if we already have workspaces
    existing_workspaces = workspace_manager.list_workspaces()
    if existing_workspaces:
        print(f"Found {len(existing_workspaces)} existing workspaces. Skipping initialization.")
        return
    
    print("Initializing default workspaces...")
    
    # Create default PostgreSQL workspace using current environment
    default_pg_workspace = create_postgresql_workspace(
        name="Local PostgreSQL",
        host=os.getenv('DB_HOST', 'localhost'),
        port=int(os.getenv('DB_PORT', 5432)),
        database=os.getenv('DB_NAME', 'postgres'),
        username=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', 'password'),
        description="Default PostgreSQL workspace using environment configuration"
    )
    
    try:
        workspace_id = workspace_manager.create_workspace(default_pg_workspace)
        print(f"✓ Created PostgreSQL workspace (ID: {workspace_id}): {default_pg_workspace.name}")
        
        # Test the connection
        test_result = workspace_manager.test_connection(default_pg_workspace)
        if test_result['success']:
            print(f"  ✓ Connection test successful: {test_result['message']}")
        else:
            print(f"  ⚠ Connection test failed: {test_result['message']}")
            
    except Exception as e:
        print(f"✗ Failed to create PostgreSQL workspace: {e}")
    
    # Create a sample Oracle workspace (will fail connection test unless Oracle is set up)
    oracle_workspace = create_oracle_workspace(
        name="Sample Oracle",
        host="localhost",
        port=1521,
        service_name="XEPDB1",
        username="system",
        password="oracle",
        description="Sample Oracle workspace configuration"
    )
    
    try:
        workspace_id = workspace_manager.create_workspace(oracle_workspace)
        print(f"✓ Created Oracle workspace (ID: {workspace_id}): {oracle_workspace.name}")
        
        # Note: Don't test Oracle connection by default as it likely won't be available
        print("  ℹ Oracle connection test skipped (requires Oracle database)")
        
    except Exception as e:
        print(f"✗ Failed to create Oracle workspace: {e}")
    
    print("Workspace initialization completed!")


if __name__ == "__main__":
    init_default_workspaces()
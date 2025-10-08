"""
Inspect the workspace database to verify data model implementation.
"""

import sqlite3
import json
import os

def inspect_workspace_database():
    """Inspect the workspace SQLite database."""
    
    # Find the database file
    app_root = os.path.dirname(__file__)
    data_dir = os.path.join(app_root, 'data')
    db_path = os.path.join(data_dir, 'workspaces.db')
    
    if not os.path.exists(db_path):
        print(f"Database not found at: {db_path}")
        return
    
    print(f"Inspecting database: {db_path}")
    print("=" * 50)
    
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        
        # Get table schema
        cursor = conn.execute("PRAGMA table_info(workspaces)")
        columns = cursor.fetchall()
        
        print("Table Schema:")
        for col in columns:
            print(f"  {col['name']}: {col['type']} {'(PK)' if col['pk'] else ''}")
        
        print("\nWorkspace Records:")
        print("-" * 50)
        
        cursor = conn.execute("SELECT * FROM workspaces ORDER BY id")
        workspaces = cursor.fetchall()
        
        for workspace in workspaces:
            print(f"ID: {workspace['id']}")
            print(f"Name: {workspace['name']}")
            print(f"Type: {workspace['database_type']}")
            print(f"Description: {workspace['description']}")
            print(f"Created: {workspace['created_at']}")
            print(f"Updated: {workspace['updated_at']}")
            print(f"Active: {bool(workspace['is_active'])}")
            
            # Parse and display connection config
            config = json.loads(workspace['connection_config'])
            print("Connection Config:")
            for key, value in config.items():
                # Mask password for security
                display_value = "***" if key == 'password' else value
                print(f"  {key}: {display_value}")
            print("-" * 50)
        
        print(f"\nTotal workspaces: {len(workspaces)}")


if __name__ == "__main__":
    inspect_workspace_database()
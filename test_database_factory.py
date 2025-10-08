"""
Test script for Database Service Factory.

This script validates the database service factory functionality including:
1. Service creation for different database types
2. Connection testing through the factory
3. Caching mechanisms
4. Session integration
5. Query execution abstraction
"""

import sys
import os
import time

# Add the parent directory to the path to import from app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.database_factory import (
    DatabaseServiceFactory, 
    get_database_service,
    test_workspace_connection,
    execute_workspace_query
)
from app.models.workspace import workspace_manager, DatabaseType


def test_service_factory():
    """Test the database service factory functionality."""
    print("=" * 60)
    print("DATABASE SERVICE FACTORY TEST")
    print("=" * 60)
    
    # Get all workspaces
    workspaces = workspace_manager.list_workspaces()
    print(f"\nFound {len(workspaces)} workspaces:")
    for ws in workspaces:
        print(f"  - ID {ws['id']}: {ws['name']} ({ws['database_type']}) - Active: {ws['is_active']}")
    
    if not workspaces:
        print("❌ No workspaces found! Please create some workspaces first.")
        return
    
    print("\n" + "-" * 60)
    print("TEST 1: Service Creation")
    print("-" * 60)
    
    # Test service creation for each workspace
    created_services = []
    for ws in workspaces:
        if not ws['is_active']:
            print(f"⏭️  Skipping inactive workspace: {ws['name']}")
            continue
            
        print(f"\n🔧 Creating service for workspace: {ws['name']} (Type: {ws['database_type']})")
        
        try:
            service = DatabaseServiceFactory.get_service_for_workspace(ws['id'])
            if service:
                created_services.append((ws, service))
                print(f"✅ Service created successfully")
                print(f"   - Service class: {service.__class__.__name__}")
                print(f"   - Workspace name: {service.workspace_name}")
                print(f"   - Database type: {service.database_type.value}")
            else:
                print(f"❌ Failed to create service")
        
        except Exception as e:
            print(f"❌ Error creating service: {e}")
    
    if not created_services:
        print("❌ No services were created successfully!")
        return
    
    print("\n" + "-" * 60)
    print("TEST 2: Cache Information")
    print("-" * 60)
    
    cache_info = DatabaseServiceFactory.get_cache_info()
    print(f"\n📊 Cache Status:")
    print(f"   - Cached workspaces: {cache_info['cached_workspaces']}")
    print(f"   - Workspace IDs: {cache_info['workspace_ids']}")
    
    for service_info in cache_info['services']:
        print(f"   - Workspace {service_info['workspace_id']}: {service_info['workspace_name']} "
              f"({service_info['database_type']}) -> {service_info['service_class']}")
    
    print("\n" + "-" * 60)
    print("TEST 3: Connection Testing")
    print("-" * 60)
    
    # Test connections for all created services
    for ws, service in created_services:
        print(f"\n🔌 Testing connection for workspace: {ws['name']}")
        
        try:
            # Test via service directly
            result = service.test_connection()
            
            if result.get('success'):
                print(f"✅ Connection test successful")
                print(f"   - Service type: {result.get('service_type', 'Unknown')}")
                print(f"   - Database type: {result.get('database_type', 'Unknown')}")
                print(f"   - Message: {result.get('message', 'No message')}")
            else:
                print(f"❌ Connection test failed: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"❌ Error during connection test: {e}")
    
    print("\n" + "-" * 60)
    print("TEST 4: Convenience Functions")
    print("-" * 60)
    
    # Test convenience functions
    if created_services:
        test_workspace = created_services[0][0]
        
        # Test get_database_service with workspace_id
        print(f"\n🎯 Testing convenience function with workspace ID {test_workspace['id']}")
        service_by_id = get_database_service(workspace_id=test_workspace['id'])
        if service_by_id:
            print(f"✅ Got service by ID: {service_by_id.__class__.__name__}")
        else:
            print(f"❌ Failed to get service by ID")
        
        # Test get_database_service with workspace_name
        print(f"\n🎯 Testing convenience function with workspace name '{test_workspace['name']}'")
        service_by_name = get_database_service(workspace_name=test_workspace['name'])
        if service_by_name:
            print(f"✅ Got service by name: {service_by_name.__class__.__name__}")
        else:
            print(f"❌ Failed to get service by name")
        
        # Test connection via convenience function
        print(f"\n🔌 Testing connection via convenience function")
        conn_result = test_workspace_connection(test_workspace['id'])
        if conn_result.get('success'):
            print(f"✅ Connection test via convenience function successful")
        else:
            print(f"❌ Connection test failed: {conn_result.get('error', 'Unknown error')}")
    
    print("\n" + "-" * 60)
    print("TEST 5: Query Execution (Sample)")
    print("-" * 60)
    
    # Test query execution for PostgreSQL workspaces
    for ws, service in created_services:
        if ws['database_type'] == 'postgresql':
            print(f"\n📊 Testing query execution for PostgreSQL workspace: {ws['name']}")
            
            try:
                # Simple query test
                sql = "SELECT version() as pg_version;"
                result = service.execute_query(sql)
                
                if result.get('success'):
                    print(f"✅ Query executed successfully")
                    print(f"   - Workspace: {result.get('workspace_name', 'Unknown')}")
                    print(f"   - Database type: {result.get('database_type', 'Unknown')}")
                else:
                    print(f"❌ Query execution failed: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                print(f"❌ Error during query execution: {e}")
            
            break  # Only test one PostgreSQL workspace
    
    # Test Oracle workspace (mock)
    for ws, service in created_services:
        if ws['database_type'] == 'oracle':
            print(f"\n📊 Testing query execution for Oracle workspace (mock): {ws['name']}")
            
            try:
                # Simple query test
                sql = "SELECT * FROM v$version WHERE rownum = 1;"
                result = service.execute_query(sql)
                
                if result.get('success'):
                    print(f"✅ Query executed successfully (mock)")
                    print(f"   - Workspace: {result.get('workspace_name', 'Unknown')}")
                    print(f"   - Database type: {result.get('database_type', 'Unknown')}")
                    print(f"   - Service type: {result.get('service_type', 'Unknown')}")
                else:
                    print(f"❌ Query execution failed: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                print(f"❌ Error during query execution: {e}")
            
            break  # Only test one Oracle workspace
    
    print("\n" + "-" * 60)
    print("TEST 6: Service Methods")
    print("-" * 60)
    
    # Test various service methods
    if created_services:
        test_workspace, test_service = created_services[0]
        
        print(f"\n🔍 Testing service methods for workspace: {test_workspace['name']}")
        
        # Test get_connection_info
        print(f"\n📋 Connection Info:")
        try:
            conn_info = test_service.get_connection_info()
            print(f"✅ Got connection info")
            for key, value in conn_info.items():
                print(f"   - {key}: {value}")
        except Exception as e:
            print(f"❌ Error getting connection info: {e}")
        
        # Test other methods (these might be mocked for some database types)
        methods_to_test = [
            ('get_system_stats', 'System Stats'),
            ('get_database_stats', 'Database Stats'),
            ('get_database_uptime', 'Database Uptime'),
            ('get_table_sizes', 'Table Sizes')
        ]
        
        for method_name, description in methods_to_test:
            print(f"\n📈 {description}:")
            try:
                method = getattr(test_service, method_name)
                result = method()
                
                if result.get('success'):
                    print(f"✅ {description} retrieved successfully")
                    if 'data' in result and isinstance(result['data'], dict):
                        # Print first few items of data
                        data_items = list(result['data'].items())[:3]
                        for key, value in data_items:
                            print(f"   - {key}: {str(value)[:100]}{'...' if len(str(value)) > 100 else ''}")
                else:
                    print(f"❌ {description} failed: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                print(f"❌ Error getting {description.lower()}: {e}")
    
    print("\n" + "-" * 60)
    print("TEST 7: Cache Management")
    print("-" * 60)
    
    # Test cache clearing
    if created_services:
        test_workspace_id = created_services[0][0]['id']
        
        print(f"\n🗑️  Testing cache clearing for workspace ID {test_workspace_id}")
        DatabaseServiceFactory.clear_cache(test_workspace_id)
        
        cache_info_after = DatabaseServiceFactory.get_cache_info()
        print(f"✅ Cache cleared. Remaining cached workspaces: {cache_info_after['cached_workspaces']}")
        
        # Recreate service to test caching again
        print(f"\n🔄 Recreating service to test caching")
        service_recreated = DatabaseServiceFactory.get_service_for_workspace(test_workspace_id)
        if service_recreated:
            print(f"✅ Service recreated successfully")
        else:
            print(f"❌ Failed to recreate service")
    
    print("\n" + "-" * 60)
    print("TEST 8: Error Handling")
    print("-" * 60)
    
    # Test with invalid workspace ID
    print(f"\n❌ Testing with invalid workspace ID (99999)")
    invalid_service = DatabaseServiceFactory.get_service_for_workspace(99999)
    if invalid_service is None:
        print(f"✅ Correctly returned None for invalid workspace ID")
    else:
        print(f"❌ Unexpectedly got service for invalid workspace ID")
    
    # Test with invalid workspace name
    print(f"\n❌ Testing with invalid workspace name ('NonExistentWorkspace')")
    invalid_service = DatabaseServiceFactory.get_service_for_workspace_name('NonExistentWorkspace')
    if invalid_service is None:
        print(f"✅ Correctly returned None for invalid workspace name")
    else:
        print(f"❌ Unexpectedly got service for invalid workspace name")
    
    print("\n" + "=" * 60)
    print("DATABASE SERVICE FACTORY TEST COMPLETED")
    print("=" * 60)


if __name__ == '__main__':
    # Initialize Flask app context for testing
    try:
        from app import create_app
        app = create_app()
        
        with app.app_context():
            test_service_factory()
    
    except ImportError:
        print("Warning: Could not import Flask app. Running tests without app context.")
        test_service_factory()
    
    except Exception as e:
        print(f"Error during testing: {e}")
        import traceback
        traceback.print_exc()
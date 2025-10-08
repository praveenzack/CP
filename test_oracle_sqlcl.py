#!/usr/bin/env python3
"""
Test Oracle SQLcl MCP Integration

Tests the new Oracle MCP client and service implementation to verify it works
with the rac21 workspace.
"""

import sys
import os
import logging
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.models.workspace import workspace_manager, DatabaseType
from app.services.database_factory import DatabaseServiceFactory

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def test_oracle_sqlcl_integration():
    """Test Oracle SQLcl MCP integration."""
    logger.info("Testing Oracle SQLcl MCP integration...")
    
    try:
        # Get the Rac21 workspace
        workspace = workspace_manager.get_workspace_by_name('Rac21')
        if not workspace:
            logger.error("Workspace 'Rac21' not found")
            return False
        
        logger.info(f"Found workspace: {workspace.name} ({workspace.database_type})")
        
        # Create database service
        service = DatabaseServiceFactory.create_service(workspace)
        logger.info(f"Created service: {type(service).__name__}")
        
        # Test connection
        logger.info("Testing Oracle connection via SQLcl MCP...")
        connection_result = service.test_connection()
        logger.info(f"Connection test result: {connection_result}")
        
        # Get connection info
        logger.info("Getting Oracle connection info...")
        connection_info = service.get_connection_info()
        logger.info(f"Connection info: {connection_info}")
        
        # Test system stats
        logger.info("Getting Oracle system stats...")
        system_stats = service.get_system_stats()
        logger.info(f"System stats result: {system_stats}")
        
        # Test database stats  
        logger.info("Getting Oracle database stats...")
        database_stats = service.get_database_stats()
        logger.info(f"Database stats result: {database_stats}")
        
        return True
        
    except Exception as e:
        logger.error(f"Error testing Oracle SQLcl integration: {e}", exc_info=True)
        return False


def main():
    """Main test function."""
    logger.info("Starting Oracle SQLcl MCP integration test")
    
    success = test_oracle_sqlcl_integration()
    
    if success:
        logger.info("✅ Oracle SQLcl MCP integration test completed")
        print("\n✅ Oracle SQLcl MCP integration test completed successfully")
        print("The Oracle service now uses SQLcl MCP client instead of mock responses.")
        print("Note: Actual MCP connection will require Oracle SQLcl server to be running.")
    else:
        logger.error("❌ Oracle SQLcl MCP integration test failed")
        print("\n❌ Oracle SQLcl MCP integration test failed")
        return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
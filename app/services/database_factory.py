"""
Database Service Factory for ContextPulse.

Provides a unified interface for different database types (PostgreSQL, Oracle)
using Model Context Protocol (MCP) clients. The factory returns appropriate
database service instances based on workspace configuration.
"""

import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Union
from enum import Enum

from app.models.workspace import WorkspaceConfig, DatabaseType, workspace_manager
from app.services.mcp_client import MCPClient
from app.services.oracle_mcp_client_simple import OracleMCPClient

logger = logging.getLogger(__name__)


class DatabaseServiceType(Enum):
    """Supported database service types."""
    POSTGRESQL = "postgresql"
    ORACLE = "oracle"


class DatabaseServiceInterface(ABC):
    """Abstract interface for database services."""
    
    def __init__(self, workspace_config: WorkspaceConfig):
        self.workspace_config = workspace_config
        self.workspace_name = workspace_config.name
        self.database_type = workspace_config.database_type
        self.connection_config = workspace_config.connection_config
        
    @abstractmethod
    def test_connection(self) -> Dict[str, Any]:
        """Test database connection."""
        pass
    
    @abstractmethod
    def execute_query(self, sql: str) -> Dict[str, Any]:
        """Execute SQL query."""
        pass
    
    @abstractmethod
    def get_system_stats(self) -> Dict[str, Any]:
        """Get system statistics."""
        pass
    
    @abstractmethod
    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics."""
        pass
    
    @abstractmethod
    def get_database_uptime(self) -> Dict[str, Any]:
        """Get database uptime information."""
        pass
    
    @abstractmethod
    def get_performance_metrics(self, start_time: str = None, end_time: str = None) -> Dict[str, Any]:
        """Get performance metrics."""
        pass
    
    @abstractmethod
    def get_table_sizes(self) -> Dict[str, Any]:
        """Get table size information."""
        pass
    
    @abstractmethod
    def get_connection_info(self) -> Dict[str, Any]:
        """Get connection information for diagnostics."""
        pass


class PostgreSQLService(DatabaseServiceInterface):
    """PostgreSQL database service using MCP."""
    
    def __init__(self, workspace_config: WorkspaceConfig):
        super().__init__(workspace_config)
        
        # Convert workspace config to MCP client config format
        self.mcp_config = self._convert_workspace_config_to_mcp()
        self.mcp_client = MCPClient(self.mcp_config)
        
        logger.info(f"PostgreSQL service initialized for workspace '{self.workspace_name}'")
    
    def _convert_workspace_config_to_mcp(self) -> Dict[str, str]:
        """Convert workspace configuration to MCP client format."""
        config = self.connection_config
        return {
            'DB_HOST': config.get('host', 'localhost'),
            'DB_PORT': str(config.get('port', 5432)),
            'DB_NAME': config.get('database', 'postgres'),
            'DB_USER': config.get('username', 'postgres'),
            'DB_PASSWORD': config.get('password', '')
        }
    
    def test_connection(self) -> Dict[str, Any]:
        """Test PostgreSQL connection via MCP."""
        logger.info(f"Testing PostgreSQL connection for workspace '{self.workspace_name}'")
        
        result = self.mcp_client.test_connection()
        
        # Add workspace context to result
        result['workspace_name'] = self.workspace_name
        result['database_type'] = 'postgresql'
        result['service_type'] = 'MCP PostgreSQL Service'
        
        return result
    
    def execute_query(self, sql: str) -> Dict[str, Any]:
        """Execute SQL query on PostgreSQL."""
        logger.debug(f"Executing PostgreSQL query for workspace '{self.workspace_name}': {sql[:100]}...")
        
        result = self.mcp_client.execute_query(sql)
        
        # Add workspace context
        result['workspace_name'] = self.workspace_name
        result['database_type'] = 'postgresql'
        
        return result
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get PostgreSQL system statistics."""
        logger.info(f"Getting PostgreSQL system stats for workspace '{self.workspace_name}'")
        
        result = self.mcp_client.get_system_stats()
        result['workspace_name'] = self.workspace_name
        
        return result
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get PostgreSQL database statistics."""
        logger.info(f"Getting PostgreSQL database stats for workspace '{self.workspace_name}'")
        
        result = self.mcp_client.get_database_stats()
        result['workspace_name'] = self.workspace_name
        
        return result
    
    def get_database_uptime(self) -> Dict[str, Any]:
        """Get PostgreSQL database uptime."""
        logger.info(f"Getting PostgreSQL uptime for workspace '{self.workspace_name}'")
        
        result = self.mcp_client.get_database_uptime()
        result['workspace_name'] = self.workspace_name
        
        return result
    
    def get_performance_metrics(self, start_time: str = None, end_time: str = None) -> Dict[str, Any]:
        """Get PostgreSQL performance metrics."""
        logger.info(f"Getting PostgreSQL performance metrics for workspace '{self.workspace_name}'")
        
        result = self.mcp_client.get_performance_metrics(start_time, end_time)
        result['workspace_name'] = self.workspace_name
        
        return result
    
    def get_table_sizes(self) -> Dict[str, Any]:
        """Get PostgreSQL table sizes."""
        logger.info(f"Getting PostgreSQL table sizes for workspace '{self.workspace_name}'")
        
        result = self.mcp_client.get_table_sizes()
        result['workspace_name'] = self.workspace_name
        
        return result
    
    def get_connection_info(self) -> Dict[str, Any]:
        """Get PostgreSQL connection information."""
        info = self.mcp_client.get_connection_info()
        info.update({
            'workspace_name': self.workspace_name,
            'database_type': 'postgresql',
            'service_type': 'PostgreSQL MCP Service',
            'workspace_description': self.workspace_config.description
        })
        
        return info


class OracleService(DatabaseServiceInterface):
    """Oracle database service using SQLcl MCP client."""
    
    def __init__(self, workspace_config: WorkspaceConfig):
        super().__init__(workspace_config)
        
        # Convert workspace config to Oracle MCP client format
        self.oracle_config = self._convert_workspace_config_to_oracle()
        
        # Initialize Oracle MCP client
        self.oracle_mcp_client = OracleMCPClient(self.oracle_config)
        
        logger.info(f"Oracle service initialized with SQLcl MCP client for workspace '{self.workspace_name}'")
    
    def _convert_workspace_config_to_oracle(self) -> Dict[str, Any]:
        """Convert workspace configuration to Oracle MCP client format."""
        config = self.connection_config
        
        # Include connection name from workspace config
        # For Oracle SQLcl MCP, we need a connection_name that matches a saved SQLcl connection
        oracle_config = {
            'host': config.get('host', 'localhost'),
            'port': config.get('port', 1521),
            'service_name': config.get('service_name', 'XEPDB1'),
            'username': config.get('username', 'system'),
            'password': config.get('password', ''),
            'connection_name': config.get('connection_name', self.workspace_name.lower())  # Use lowercase for SQLcl
        }
        
        return oracle_config
    
    def test_connection(self) -> Dict[str, Any]:
        """Test Oracle connection via SQLcl MCP."""
        logger.info(f"Testing Oracle connection for workspace '{self.workspace_name}' via SQLcl MCP")
        
        result = self.oracle_mcp_client.test_connection()
        
        # Enhance result with workspace context
        if result.get('success'):
            result.update({
                'workspace_name': self.workspace_name,
                'database_type': 'oracle',
                'workspace_description': self.workspace_config.description
            })
        
        return result
    
    def execute_query(self, sql: str) -> Dict[str, Any]:
        """Execute SQL query on Oracle via SQLcl MCP."""
        logger.debug(f"Executing Oracle query for workspace '{self.workspace_name}' via SQLcl MCP: {sql[:100]}...")
        
        result = self.oracle_mcp_client.execute_query(sql)
        
        # Enhance result with workspace context
        if result.get('success'):
            result.update({
                'workspace_name': self.workspace_name,
                'database_type': 'oracle'
            })
        
        return result
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get Oracle system statistics via SQLcl MCP."""
        logger.info(f"Getting Oracle system stats for workspace '{self.workspace_name}' via SQLcl MCP")
        
        result = self.oracle_mcp_client.get_system_stats()
        
        # Enhance result with workspace context
        if result.get('success'):
            result.update({
                'workspace_name': self.workspace_name,
                'database_type': 'oracle'
            })
        
        return result
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get Oracle database statistics via SQLcl MCP."""
        logger.info(f"Getting Oracle database stats for workspace '{self.workspace_name}' via SQLcl MCP")
        
        result = self.oracle_mcp_client.get_database_stats()
        
        # Enhance result with workspace context
        if result.get('success'):
            result.update({
                'workspace_name': self.workspace_name,
                'database_type': 'oracle'
            })
        
        return result
    
    def get_database_uptime(self) -> Dict[str, Any]:
        """Get Oracle database uptime via SQLcl MCP."""
        logger.info(f"Getting Oracle uptime for workspace '{self.workspace_name}' via SQLcl MCP")
        
        result = self.oracle_mcp_client.get_database_uptime()
        
        # Enhance result with workspace context
        if result.get('success'):
            result.update({
                'workspace_name': self.workspace_name,
                'database_type': 'oracle'
            })
        
        return result
    
    def get_performance_metrics(self, start_time: str = None, end_time: str = None) -> Dict[str, Any]:
        """Get Oracle performance metrics via SQLcl MCP."""
        logger.info(f"Getting Oracle performance metrics for workspace '{self.workspace_name}' via SQLcl MCP")
        
        result = self.oracle_mcp_client.get_performance_metrics(start_time, end_time)
        
        # Enhance result with workspace context
        if result.get('success'):
            result.update({
                'workspace_name': self.workspace_name,
                'database_type': 'oracle'
            })
        
        return result
    
    def get_table_sizes(self) -> Dict[str, Any]:
        """Get Oracle table sizes via SQLcl MCP."""
        logger.info(f"Getting Oracle table sizes for workspace '{self.workspace_name}' via SQLcl MCP")
        
        result = self.oracle_mcp_client.get_table_sizes()
        
        # Enhance result with workspace context
        if result.get('success'):
            result.update({
                'workspace_name': self.workspace_name,
                'database_type': 'oracle'
            })
        
        return result
    
    def get_connection_info(self) -> Dict[str, Any]:
        """Get Oracle connection information."""
        base_info = self.oracle_mcp_client.get_connection_info()
        
        # Enhance with workspace context
        base_info.update({
            'workspace_name': self.workspace_name,
            'database_type': 'oracle',
            'workspace_description': self.workspace_config.description,
            'implementation_status': 'Production - Using Oracle SQLcl MCP Server'
        })
        
        return base_info


class DatabaseServiceFactory:
    """Factory for creating database service instances based on workspace configuration."""
    
    _service_cache: Dict[int, DatabaseServiceInterface] = {}
    
    @classmethod
    def create_service(cls, workspace_config: WorkspaceConfig) -> DatabaseServiceInterface:
        """Create a database service instance based on workspace configuration."""
        
        if workspace_config.database_type == DatabaseType.POSTGRESQL:
            logger.info(f"Creating PostgreSQL service for workspace '{workspace_config.name}'")
            return PostgreSQLService(workspace_config)
        
        elif workspace_config.database_type == DatabaseType.ORACLE:
            logger.info(f"Creating Oracle service for workspace '{workspace_config.name}'")
            return OracleService(workspace_config)
        
        else:
            raise ValueError(f"Unsupported database type: {workspace_config.database_type}")
    
    @classmethod
    def get_service_for_workspace(cls, workspace_id: int) -> Optional[DatabaseServiceInterface]:
        """Get database service for a workspace ID."""
        
        # Check cache first
        if workspace_id in cls._service_cache:
            logger.debug(f"Returning cached service for workspace ID {workspace_id}")
            return cls._service_cache[workspace_id]
        
        # Load workspace configuration
        workspace_config = workspace_manager.get_workspace(workspace_id)
        if not workspace_config:
            logger.error(f"Workspace not found: {workspace_id}")
            return None
        
        if not workspace_config.is_active:
            logger.error(f"Workspace is inactive: {workspace_id}")
            return None
        
        # Create and cache service
        try:
            service = cls.create_service(workspace_config)
            cls._service_cache[workspace_id] = service
            logger.info(f"Created and cached service for workspace '{workspace_config.name}' (ID: {workspace_id})")
            return service
        
        except Exception as e:
            logger.error(f"Failed to create service for workspace {workspace_id}: {e}")
            return None
    
    @classmethod
    def get_service_for_workspace_name(cls, workspace_name: str) -> Optional[DatabaseServiceInterface]:
        """Get database service for a workspace name."""
        
        workspace_config = workspace_manager.get_workspace_by_name(workspace_name)
        if not workspace_config:
            logger.error(f"Workspace not found: {workspace_name}")
            return None
        
        # Find workspace ID to use existing caching logic
        workspaces = workspace_manager.list_workspaces()
        workspace_id = None
        
        for ws in workspaces:
            if ws['name'] == workspace_name:
                workspace_id = ws['id']
                break
        
        if workspace_id is None:
            logger.error(f"Could not find workspace ID for name: {workspace_name}")
            return None
        
        return cls.get_service_for_workspace(workspace_id)
    
    @classmethod
    def get_service_from_session(cls, session: Dict[str, Any]) -> Optional[DatabaseServiceInterface]:
        """Get database service from Flask session."""
        
        current_workspace_id = session.get('current_workspace_id')
        if not current_workspace_id:
            logger.warning("No current workspace in session")
            return None
        
        return cls.get_service_for_workspace(current_workspace_id)
    
    @classmethod
    def clear_cache(cls, workspace_id: int = None):
        """Clear service cache for a specific workspace or all workspaces."""
        
        if workspace_id is not None:
            if workspace_id in cls._service_cache:
                del cls._service_cache[workspace_id]
                logger.info(f"Cleared cache for workspace ID {workspace_id}")
        else:
            cls._service_cache.clear()
            logger.info("Cleared all service cache")
    
    @classmethod
    def get_cache_info(cls) -> Dict[str, Any]:
        """Get information about the service cache."""
        
        cache_info = {
            'cached_workspaces': len(cls._service_cache),
            'workspace_ids': list(cls._service_cache.keys()),
            'services': []
        }
        
        for workspace_id, service in cls._service_cache.items():
            cache_info['services'].append({
                'workspace_id': workspace_id,
                'workspace_name': service.workspace_name,
                'database_type': service.database_type.value,
                'service_class': service.__class__.__name__
            })
        
        return cache_info
    
    @classmethod
    def test_all_cached_services(cls) -> Dict[str, Any]:
        """Test connections for all cached services."""
        
        results = {
            'tested_services': 0,
            'successful_connections': 0,
            'failed_connections': 0,
            'results': []
        }
        
        for workspace_id, service in cls._service_cache.items():
            try:
                logger.info(f"Testing cached service for workspace '{service.workspace_name}'")
                test_result = service.test_connection()
                
                results['tested_services'] += 1
                
                if test_result.get('success'):
                    results['successful_connections'] += 1
                else:
                    results['failed_connections'] += 1
                
                results['results'].append({
                    'workspace_id': workspace_id,
                    'workspace_name': service.workspace_name,
                    'database_type': service.database_type.value,
                    'connection_test': test_result
                })
                
            except Exception as e:
                logger.error(f"Error testing service for workspace {workspace_id}: {e}")
                results['failed_connections'] += 1
                results['results'].append({
                    'workspace_id': workspace_id,
                    'workspace_name': getattr(service, 'workspace_name', 'Unknown'),
                    'database_type': getattr(service, 'database_type', 'Unknown'),
                    'connection_test': {'success': False, 'error': str(e)}
                })
        
        return results


# Convenience functions for common operations
def get_database_service(workspace_id: int = None, workspace_name: str = None, 
                        session: Dict[str, Any] = None) -> Optional[DatabaseServiceInterface]:
    """
    Get a database service instance.
    
    Priority order:
    1. workspace_id (if provided)
    2. workspace_name (if provided) 
    3. session (if provided)
    """
    
    if workspace_id is not None:
        return DatabaseServiceFactory.get_service_for_workspace(workspace_id)
    
    elif workspace_name is not None:
        return DatabaseServiceFactory.get_service_for_workspace_name(workspace_name)
    
    elif session is not None:
        return DatabaseServiceFactory.get_service_from_session(session)
    
    else:
        logger.error("No workspace identifier provided")
        return None


def test_workspace_connection(workspace_id: int) -> Dict[str, Any]:
    """Test connection for a specific workspace."""
    
    service = DatabaseServiceFactory.get_service_for_workspace(workspace_id)
    if not service:
        return {
            'success': False,
            'error': f'Could not create service for workspace {workspace_id}'
        }
    
    return service.test_connection()


def execute_workspace_query(workspace_id: int, sql: str) -> Dict[str, Any]:
    """Execute a query on a specific workspace."""
    
    service = DatabaseServiceFactory.get_service_for_workspace(workspace_id)
    if not service:
        return {
            'success': False,
            'error': f'Could not create service for workspace {workspace_id}'
        }
    
    return service.execute_query(sql)
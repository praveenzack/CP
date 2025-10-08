"""
Direct Oracle MCP Client for ContextPulse

This module directly imports and uses the Oracle MCP Server components
to communicate with the Oracle database.
"""

import sys
import os
import asyncio
import logging
from pathlib import Path
from typing import Dict, Any, Optional

# Add Oracle MCP server to Python path
oracle_mcp_path = Path("C:/Projects/ContextPulse/oracle-mcp-server")
if str(oracle_mcp_path) not in sys.path:
    sys.path.insert(0, str(oracle_mcp_path))

# Initialize module-level variables
ORACLE_MCP_AVAILABLE = False
DatabaseContext = None
format_sql_query_result = None
original_cwd = os.getcwd()

# Import Oracle MCP server components
try:
    # Change to Oracle MCP server directory for imports
    os.chdir(str(oracle_mcp_path))
    
    from db_context import DatabaseContext
    from db_context.schema.formatter import format_sql_query_result
    ORACLE_MCP_AVAILABLE = True
    
    # Restore original directory
    os.chdir(original_cwd)
except ImportError as e:
    ORACLE_MCP_AVAILABLE = False
    DatabaseContext = None
    format_sql_query_result = None
    # Restore original directory in case of error
    try:
        os.chdir(original_cwd)
    except:
        pass
except Exception as e:
    ORACLE_MCP_AVAILABLE = False
    DatabaseContext = None
    format_sql_query_result = None
    # Restore original directory in case of error
    try:
        os.chdir(original_cwd) 
    except:
        pass

logger = logging.getLogger(__name__)


class OracleMCPClient:
    """
    Oracle MCP Client using direct integration with Oracle MCP Server components.
    
    This client directly uses the DatabaseContext from the Oracle MCP server
    to execute queries and get database information.
    """
    
    def __init__(self, connection_config: Dict[str, Any]):
        """Initialize Oracle MCP client."""
        self.connection_config = connection_config
        self.connection_name = connection_config.get('connection_name', 'default_oracle')
        
        # Build connection string for Oracle MCP server
        host = connection_config.get('host', 'localhost')
        port = connection_config.get('port', 1521)
        service = connection_config.get('service_name', 'XEPDB1')
        username = connection_config.get('username', 'system')
        password = connection_config.get('password', '')
        
        # Oracle connection string format for MCP server
        self.oracle_connection_string = f"{username}/{password}@{host}:{port}/{service}"
        self.connection_string_safe = f"oracle://{username}:***@{host}:{port}/{service}"
        
        # Initialize database context if Oracle MCP is available
        self.db_context = None
        if ORACLE_MCP_AVAILABLE:
            try:
                cache_dir = Path("C:/Projects/ContextPulse/oracle-mcp-server/.cache")
                cache_dir.mkdir(parents=True, exist_ok=True)
                
                self.db_context = DatabaseContext(
                    connection_string=self.oracle_connection_string,
                    cache_path=cache_dir / 'schema_cache.json',
                    target_schema='aci',  # Use the aci schema as shown in server logs
                    use_thick_mode=False,
                    lib_dir=None,
                    read_only=True
                )
                logger.info(f"Oracle MCP DatabaseContext initialized for connection '{self.connection_name}'")
            except Exception as e:
                logger.error(f"Failed to initialize Oracle MCP DatabaseContext: {e}")
                self.db_context = None
        
        logger.info(f"Oracle MCP client initialized for connection '{self.connection_name}'")
    
    def test_connection(self) -> Dict[str, Any]:
        """Test Oracle database connection via Oracle MCP server."""
        try:
            logger.info(f"Testing Oracle connection '{self.connection_name}' via Oracle MCP server")
            
            if not ORACLE_MCP_AVAILABLE or not self.db_context:
                return {
                    'success': False,
                    'error': 'Oracle MCP server components not available',
                    'connection_name': self.connection_name
                }
            
            # Run async test
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result = loop.run_until_complete(self._async_test_connection())
                return result
            finally:
                loop.close()
                
        except Exception as e:
            logger.error(f"Oracle connection test error: {e}")
            return {
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__,
                'connection_name': self.connection_name
            }
    
    async def _async_test_connection(self) -> Dict[str, Any]:
        """Async version of connection test."""
        try:
            # Initialize the database context
            await self.db_context.initialize()
            
            # Test by getting database vendor info
            vendor_info = await self.db_context.get_database_info()
            
            if vendor_info:
                return {
                    'success': True,
                    'message': f'Oracle connection successful via Oracle MCP server',
                    'connection_name': self.connection_name,
                    'service_type': 'Oracle MCP Server (Direct)',
                    'data': {
                        'oracle_available': True,
                        'mcp_server_available': True,
                        'vendor_info': vendor_info,
                        'connection_details': {
                            'host': self.connection_config.get('host'),
                            'port': self.connection_config.get('port'),
                            'service_name': self.connection_config.get('service_name'),
                            'username': self.connection_config.get('username')
                        }
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'Failed to get database vendor information',
                    'connection_name': self.connection_name
                }
                
        except Exception as e:
            logger.error(f"Async connection test error: {e}")
            return {
                'success': False,
                'error': str(e),
                'connection_name': self.connection_name
            }
        finally:
            # Close the context
            try:
                await self.db_context.close()
            except:
                pass
    
    def execute_query(self, sql: str) -> Dict[str, Any]:
        """Execute SQL query on Oracle via Oracle MCP server."""
        try:
            logger.debug(f"Executing Oracle query via Oracle MCP server: {sql[:100]}...")
            
            if not ORACLE_MCP_AVAILABLE or not self.db_context:
                return {
                    'success': False,
                    'error': 'Oracle MCP server components not available',
                    'sql': sql
                }
            
            # Run async query
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result = loop.run_until_complete(self._async_execute_query(sql))
                return result
            finally:
                loop.close()
                
        except Exception as e:
            logger.error(f"Oracle query execution error: {e}")
            return {
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__,
                'sql': sql
            }
    
    async def _async_execute_query(self, sql: str) -> Dict[str, Any]:
        """Async version of query execution."""
        try:
            # Initialize the database context
            await self.db_context.initialize()
            
            # Execute the query using the MCP server's run_sql_query functionality
            result = await self.db_context.run_sql_query(sql, max_rows=100)
            
            if result and result.get('rows'):
                # Format the result using MCP server's formatter
                formatted_result = format_sql_query_result(result)
                
                return {
                    'success': True,
                    'data': {
                        'content': [{'text': formatted_result}]
                    },
                    'sql': sql,
                    'service_type': 'Oracle MCP Server (Direct)'
                }
            elif result and result.get('message'):
                return {
                    'success': True,
                    'data': {
                        'content': [{'text': result['message']}]
                    },
                    'sql': sql,
                    'service_type': 'Oracle MCP Server (Direct)'
                }
            else:
                return {
                    'success': False,
                    'error': 'Query execution returned no result',
                    'sql': sql
                }
                
        except Exception as e:
            logger.error(f"Async query execution error: {e}")
            return {
                'success': False,
                'error': str(e),
                'sql': sql
            }
        finally:
            # Close the context
            try:
                await self.db_context.close()
            except:
                pass
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get Oracle system statistics via Oracle MCP server."""
        try:
            logger.info("Getting Oracle system statistics via Oracle MCP server")
            
            # Get database vendor info first
            vendor_info_result = self.test_connection()
            vendor_info = vendor_info_result.get('data', {}).get('vendor_info') if vendor_info_result.get('success') else None
            
            # Execute system stats query
            sql = """
            SELECT 
                i.instance_name,
                d.name as database_name,
                i.host_name,
                i.version,
                i.startup_time,
                i.status,
                ROUND((SYSDATE - i.startup_time) * 24 * 60 * 60) as uptime_seconds,
                ROUND(SYSDATE - i.startup_time) as uptime_days
            FROM v$instance i, v$database d
            """
            
            query_result = self.execute_query(sql)
            
            if query_result.get('success'):
                return {
                    'success': True,
                    'data': {
                        'content': query_result['data']['content'],
                        'vendor_info': vendor_info,
                        'oracle_mcp_server': True
                    },
                    'query_type': 'system_stats',
                    'service_type': 'Oracle MCP Server (Direct)'
                }
            else:
                return query_result
                
        except Exception as e:
            logger.error(f"Error getting Oracle system stats: {e}")
            return {
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__
            }
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get Oracle database statistics via Oracle MCP server."""
        try:
            logger.info("Getting Oracle database statistics via Oracle MCP server")
            
            # Oracle database stats query
            sql = """
            SELECT 
                (SELECT COUNT(*) FROM v$session WHERE status = 'ACTIVE') as active_sessions,
                (SELECT COUNT(*) FROM v$session) as total_sessions,
                (SELECT ROUND(SUM(bytes)/1024/1024/1024, 2) FROM dba_data_files) as database_size_gb,
                (SELECT COUNT(*) FROM dba_tables WHERE owner = 'ACI') as aci_tables_count
            FROM dual
            """
            
            result = self.execute_query(sql)
            
            if result.get('success'):
                return {
                    'success': True,
                    'data': result['data'],
                    'query_type': 'database_stats',
                    'service_type': 'Oracle MCP Server (Direct)'
                }
            else:
                return result
                
        except Exception as e:
            logger.error(f"Error getting Oracle database stats: {e}")
            return {
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__
            }
    
    def get_database_uptime(self) -> Dict[str, Any]:
        """Get Oracle database uptime via Oracle MCP server."""
        try:
            logger.info("Getting Oracle database uptime via Oracle MCP server")
            
            # Oracle uptime query
            sql = """
            SELECT 
                startup_time as database_start_time,
                SYSDATE as current_time,
                ROUND((SYSDATE - startup_time) * 24 * 60 * 60) as uptime_seconds,
                ROUND(SYSDATE - startup_time) as uptime_days,
                ROUND(MOD((SYSDATE - startup_time) * 24, 24)) as uptime_hours,
                ROUND(MOD((SYSDATE - startup_time) * 24 * 60, 60)) as uptime_minutes
            FROM v$instance
            """
            
            result = self.execute_query(sql)
            
            if result.get('success'):
                return {
                    'success': True,
                    'data': result['data'],
                    'query_type': 'database_uptime',
                    'service_type': 'Oracle MCP Server (Direct)'
                }
            else:
                return result
                
        except Exception as e:
            logger.error(f"Error getting Oracle database uptime: {e}")
            return {
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__
            }
    
    def get_performance_metrics(self, start_time: str = None, end_time: str = None) -> Dict[str, Any]:
        """Get Oracle performance metrics via Oracle MCP server."""
        try:
            logger.info("Getting Oracle performance metrics via Oracle MCP server")
            
            # Oracle performance metrics query focusing on ACI schema
            sql = """
            SELECT 
                t.owner,
                t.table_name,
                NVL(s.num_rows, 0) as num_rows,
                NVL(s.blocks, 0) as blocks,
                NVL(s.avg_row_len, 0) as avg_row_len,
                NVL(s.last_analyzed, TO_DATE('1900-01-01', 'YYYY-MM-DD')) as last_analyzed,
                ROUND(NVL(ts.bytes, 0) / 1024 / 1024, 2) as size_mb
            FROM dba_tables t
            LEFT JOIN dba_tab_statistics s ON t.owner = s.owner AND t.table_name = s.table_name
            LEFT JOIN (
                SELECT 
                    owner, 
                    segment_name, 
                    SUM(bytes) as bytes 
                FROM dba_segments 
                WHERE segment_type = 'TABLE' 
                GROUP BY owner, segment_name
            ) ts ON t.owner = ts.owner AND t.table_name = ts.segment_name
            WHERE t.owner = 'ACI'
            ORDER BY ts.bytes DESC NULLS LAST
            FETCH FIRST 50 ROWS ONLY
            """
            
            result = self.execute_query(sql)
            
            if result.get('success'):
                return {
                    'success': True,
                    'data': result['data'],
                    'query_type': 'performance_metrics',
                    'service_type': 'Oracle MCP Server (Direct)'
                }
            else:
                return result
                
        except Exception as e:
            logger.error(f"Error getting Oracle performance metrics: {e}")
            return {
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__
            }
    
    def get_table_sizes(self) -> Dict[str, Any]:
        """Get Oracle table sizes via Oracle MCP server."""
        try:
            logger.info("Getting Oracle table sizes via Oracle MCP server")
            
            # Oracle table sizes query focusing on ACI schema
            sql = """
            SELECT 
                ds.owner,
                ds.segment_name as table_name,
                ds.segment_type,
                ROUND(ds.bytes / 1024 / 1024, 2) as size_mb,
                ds.bytes as size_bytes,
                NVL(dt.num_rows, 0) as num_rows,
                NVL(dt.blocks, 0) as blocks,
                NVL(dt.last_analyzed, TO_DATE('1900-01-01', 'YYYY-MM-DD')) as last_analyzed
            FROM dba_segments ds
            LEFT JOIN dba_tables dt ON ds.owner = dt.owner AND ds.segment_name = dt.table_name
            WHERE ds.segment_type = 'TABLE'
            AND ds.owner = 'ACI'
            ORDER BY ds.bytes DESC
            FETCH FIRST 100 ROWS ONLY
            """
            
            result = self.execute_query(sql)
            
            if result.get('success'):
                return {
                    'success': True,
                    'data': {
                        'content': result['data']['content'],
                        'oracle_mcp_server': True,
                        'schema_focus': 'ACI (222 tables cached)'
                    },
                    'query_type': 'table_sizes',
                    'service_type': 'Oracle MCP Server (Direct)'
                }
            else:
                return result
                
        except Exception as e:
            logger.error(f"Error getting Oracle table sizes: {e}")
            return {
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__
            }
    
    def get_connection_info(self) -> Dict[str, Any]:
        """Get Oracle connection information."""
        return {
            'connection_string_safe': self.connection_string_safe,
            'connection_name': self.connection_name,
            'oracle_mcp_server_available': ORACLE_MCP_AVAILABLE and self.db_context is not None,
            'config': {
                'host': self.connection_config.get('host', 'localhost'),
                'port': self.connection_config.get('port', 1521),
                'service_name': self.connection_config.get('service_name', 'XEPDB1'),
                'username': self.connection_config.get('username', 'system'),
                'password_set': bool(self.connection_config.get('password'))
            },
            'mcp_server': 'Oracle MCP Server (danielmeppiel/oracle-mcp-server) - Direct Integration',
            'implementation_status': 'Production - Direct Oracle MCP Server Integration' if ORACLE_MCP_AVAILABLE else 'Error - Oracle MCP Server Components Not Available',
            'mcp_server_info': {
                'integration_type': 'Direct Import',
                'schema_cached': 'ACI (222 tables)',
                'github_repo': 'https://github.com/danielmeppiel/oracle-mcp-server',
                'features': [
                    'Direct Database Connection',
                    'Smart Schema Caching (Active)',
                    'SQL Query Execution', 
                    'Table Schema Lookup',
                    'Relationship Mapping',
                    'Performance Analysis'
                ]
            }
        }
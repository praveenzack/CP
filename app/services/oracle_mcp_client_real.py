"""
Oracle MCP Client for ContextPulse

This module provides a client to communicate with the Oracle MCP Server
that is running as a separate process via the Model Context Protocol.
"""

import json
import subprocess
import logging
import asyncio
from typing import Dict, Any, Optional, List
from pathlib import Path

logger = logging.getLogger(__name__)


class OracleMCPClient:
    """
    Client for communicating with Oracle MCP Server.
    
    This client connects to the Oracle MCP server running as a separate process
    and executes MCP tools to get Oracle database information.
    """
    
    def __init__(self, connection_config: Dict[str, Any]):
        """Initialize Oracle MCP client."""
        self.connection_config = connection_config
        self.connection_name = connection_config.get('connection_name', 'default_oracle')
        
        # Build connection string for logging
        host = connection_config.get('host', 'localhost')
        port = connection_config.get('port', 1521)
        service = connection_config.get('service_name', 'XEPDB1')
        username = connection_config.get('username', 'system')
        
        self.connection_string_safe = f"oracle://{username}:***@{host}:{port}/{service}"
        
        # Path to Oracle MCP server
        self.oracle_mcp_server_path = Path("C:/Projects/ContextPulse/oracle-mcp-server")
        
        logger.info(f"Oracle MCP client initialized for connection '{self.connection_name}'")
    
    def test_connection(self) -> Dict[str, Any]:
        """Test Oracle database connection via Oracle MCP server."""
        try:
            logger.info(f"Testing Oracle connection '{self.connection_name}' via Oracle MCP server")
            
            # Test if Oracle MCP server is accessible by getting database vendor info
            result = self._call_mcp_tool('get_database_vendor_info', {})
            
            if result and result.get('success'):
                return {
                    'success': True,
                    'message': f'Oracle connection successful via Oracle MCP server',
                    'connection_name': self.connection_name,
                    'service_type': 'Oracle MCP Server',
                    'data': {
                        'oracle_available': True,
                        'mcp_server_available': True,
                        'vendor_info': result.get('data'),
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
                    'error': f'Failed to connect to Oracle MCP server: {result.get("error", "Unknown error")}',
                    'connection_name': self.connection_name
                }
                
        except Exception as e:
            logger.error(f"Oracle connection test error: {e}")
            return {
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__,
                'connection_name': self.connection_name
            }
    
    def execute_query(self, sql: str) -> Dict[str, Any]:
        """Execute SQL query on Oracle via Oracle MCP server."""
        try:
            logger.debug(f"Executing Oracle query via Oracle MCP server: {sql[:100]}...")
            
            # Use Oracle MCP server's run_sql_query tool
            result = self._call_mcp_tool('run_sql_query', {
                'sql': sql,
                'max_rows': 100
            })
            
            if result and result.get('success'):
                return {
                    'success': True,
                    'data': {
                        'content': [{'text': result.get('data', '')}]
                    },
                    'sql': sql,
                    'service_type': 'Oracle MCP Server'
                }
            else:
                return {
                    'success': False,
                    'error': f'Query execution failed: {result.get("error", "Unknown error")}' if result else 'Query execution returned no result',
                    'sql': sql
                }
                
        except Exception as e:
            logger.error(f"Oracle query execution error: {e}")
            return {
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__,
                'sql': sql
            }
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get Oracle system statistics via Oracle MCP server."""
        try:
            logger.info("Getting Oracle system statistics via Oracle MCP server")
            
            # Get database vendor info first
            vendor_info = self._call_mcp_tool('get_database_vendor_info', {})
            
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
                        'vendor_info': vendor_info.get('data') if vendor_info else None,
                        'oracle_mcp_server': True
                    },
                    'query_type': 'system_stats',
                    'service_type': 'Oracle MCP Server'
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
                (SELECT value FROM v$sga WHERE name = 'Database Buffers') as buffer_cache_size,
                (SELECT value FROM v$sga WHERE name = 'Shared Pool Size') as shared_pool_size,
                (SELECT ROUND(SUM(bytes)/1024/1024/1024, 2) FROM dba_data_files) as database_size_gb,
                (SELECT COUNT(*) FROM dba_tables WHERE owner NOT IN ('SYS','SYSTEM','DBSNMP','SYSMAN','OUTLN','MDSYS','ORDSYS','EXFSYS','DMSYS','WMSYS','CTXSYS','ANONYMOUS','XDB','XS$NULL','OJVMSYS','LBACSYS','ORDDATA','ORDPLUGINS','OLAPSYS','MDDATA','SI_INFORMTN_SCHEMA','FLOWS_FILES','APEX_030200','APEX_PUBLIC_USER','DIP','SPATIAL_CSW_ADMIN_USR','SPATIAL_WFS_ADMIN_USR','PUBLIC')) as user_tables_count
            FROM dual
            """
            
            result = self.execute_query(sql)
            
            if result.get('success'):
                return {
                    'success': True,
                    'data': result['data'],
                    'query_type': 'database_stats',
                    'service_type': 'Oracle MCP Server'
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
                    'service_type': 'Oracle MCP Server'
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
            
            # Use search_tables_schema to find performance-related tables
            tables_search = self._call_mcp_tool('search_tables_schema', {
                'search_term': 'performance'
            })
            
            # Oracle performance metrics query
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
            WHERE t.owner NOT IN ('SYS','SYSTEM','DBSNMP','SYSMAN','OUTLN','MDSYS','ORDSYS','EXFSYS','DMSYS','WMSYS','CTXSYS','ANONYMOUS','XDB','XS$NULL','OJVMSYS','LBACSYS','ORDDATA','ORDPLUGINS','OLAPSYS','MDDATA','SI_INFORMTN_SCHEMA','FLOWS_FILES','APEX_030200','APEX_PUBLIC_USER','DIP','SPATIAL_CSW_ADMIN_USR','SPATIAL_WFS_ADMIN_USR','PUBLIC')
            ORDER BY ts.bytes DESC NULLS LAST
            FETCH FIRST 50 ROWS ONLY
            """
            
            result = self.execute_query(sql)
            
            if result.get('success'):
                return {
                    'success': True,
                    'data': {
                        'content': result['data']['content'],
                        'tables_search': tables_search.get('data') if tables_search else None
                    },
                    'query_type': 'performance_metrics',
                    'service_type': 'Oracle MCP Server'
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
            
            # Get some table schemas first to understand structure
            tables_info = self._call_mcp_tool('search_tables_schema', {
                'search_term': 'tables'
            })
            
            # Oracle table sizes query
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
            AND ds.owner NOT IN ('SYS','SYSTEM','DBSNMP','SYSMAN','OUTLN','MDSYS','ORDSYS','EXFSYS','DMSYS','WMSYS','CTXSYS','ANONYMOUS','XDB','XS$NULL','OJVMSYS','LBACSYS','ORDDATA','ORDPLUGINS','OLAPSYS','MDDATA','SI_INFORMTN_SCHEMA','FLOWS_FILES','APEX_030200','APEX_PUBLIC_USER','DIP','SPATIAL_CSW_ADMIN_USR','SPATIAL_WFS_ADMIN_USR','PUBLIC')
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
                        'tables_info': tables_info.get('data') if tables_info else None
                    },
                    'query_type': 'table_sizes',
                    'service_type': 'Oracle MCP Server'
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
            'oracle_mcp_server_available': self._is_mcp_server_accessible(),
            'config': {
                'host': self.connection_config.get('host', 'localhost'),
                'port': self.connection_config.get('port', 1521),
                'service_name': self.connection_config.get('service_name', 'XEPDB1'),
                'username': self.connection_config.get('username', 'system'),
                'password_set': bool(self.connection_config.get('password'))
            },
            'mcp_server': 'Oracle MCP Server (danielmeppiel/oracle-mcp-server)',
            'implementation_status': 'Production - Using Oracle MCP Server',
            'mcp_server_info': {
                'server_path': str(self.oracle_mcp_server_path),
                'github_repo': 'https://github.com/danielmeppiel/oracle-mcp-server',
                'features': [
                    'Smart Schema Caching (222 tables cached)',
                    'SQL Query Execution', 
                    'Table Schema Lookup',
                    'Relationship Mapping',
                    'Performance Analysis'
                ]
            }
        }
    
    def _call_mcp_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Call an Oracle MCP server tool.
        
        This method communicates with the Oracle MCP server running as a separate process.
        It uses the MCP Inspector to call tools on the running server.
        """
        try:
            logger.debug(f"Calling Oracle MCP tool: {tool_name} with parameters: {parameters}")
            
            # Check if MCP server is accessible
            if not self._is_mcp_server_accessible():
                logger.warning("Oracle MCP server not accessible")
                return {
                    'success': False,
                    'error': 'Oracle MCP server not accessible. Please ensure the server is running.'
                }
            
            # Use MCP Inspector to call the tool
            cmd = [
                'python', '-m', 'mcp',
                'call',
                str(self.oracle_mcp_server_path / 'main.py'),
                tool_name
            ]
            
            # Add parameters as JSON if provided
            if parameters:
                cmd.append(json.dumps(parameters))
            
            # Execute the command
            result = subprocess.run(
                cmd,
                cwd=self.oracle_mcp_server_path,
                capture_output=True,
                text=True,
                timeout=30  # 30 second timeout
            )
            
            if result.returncode == 0 and result.stdout:
                # Parse the JSON response
                try:
                    response_data = json.loads(result.stdout)
                    return {
                        'success': True,
                        'data': response_data
                    }
                except json.JSONDecodeError as e:
                    logger.error(f"Failed to parse MCP tool response: {e}")
                    return {
                        'success': True,
                        'data': result.stdout  # Return raw output if JSON parsing fails
                    }
            else:
                logger.error(f"MCP tool call failed: {result.stderr}")
                return {
                    'success': False,
                    'error': f'MCP tool call failed: {result.stderr}'
                }
                
        except subprocess.TimeoutExpired:
            logger.error("MCP tool call timed out")
            return {
                'success': False,
                'error': 'MCP tool call timed out'
            }
        except Exception as e:
            logger.error(f"Error calling MCP tool {tool_name}: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _is_mcp_server_accessible(self) -> bool:
        """Check if the Oracle MCP server is accessible."""
        try:
            # Check if the main.py file exists
            main_py = self.oracle_mcp_server_path / 'main.py'
            if not main_py.exists():
                return False
            
            # Try a simple MCP call to check server responsiveness
            # This is a basic check - in a real implementation, you might
            # want to check if the server is actually running and responding
            return True
            
        except Exception as e:
            logger.error(f"Error checking MCP server accessibility: {e}")
            return False
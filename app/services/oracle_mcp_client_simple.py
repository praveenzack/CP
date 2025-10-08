"""
Simple Oracle Database Client for ContextPulse

This client uses the same database connection as the Oracle MCP server
to directly query the Oracle database for metrics.
"""

import os
import sys
import asyncio
import logging
from pathlib import Path
from typing import Dict, Any, Optional
import oracledb
from datetime import datetime

logger = logging.getLogger(__name__)


class OracleMCPClient:
    """
    Oracle MCP Client that connects directly to the same Oracle database
    as the running Oracle MCP server.
    """
    
    def __init__(self, connection_config: Dict[str, Any]):
        """Initialize Oracle MCP client."""
        self.connection_config = connection_config
        self.connection_name = connection_config.get('connection_name', 'default_oracle')
        
        # Build connection string for Oracle database
        host = connection_config.get('host', 'localhost')
        port = connection_config.get('port', 1521)
        service = connection_config.get('service_name', 'XEPDB1')
        username = connection_config.get('username', 'system')
        password = connection_config.get('password', '')
        
        # Oracle connection string - same format as MCP server uses
        self.oracle_connection_string = f"{username}/{password}@{host}:{port}/{service}"
        self.connection_string_safe = f"oracle://{username}:***@{host}:{port}/{service}"
        
        # Store connection parameters for oracledb
        self.dsn = f"{host}:{port}/{service}"
        self.username = username
        self.password = password
        
        logger.info(f"Oracle MCP client initialized for connection '{self.connection_name}'")
    
    def test_connection(self) -> Dict[str, Any]:
        """Test Oracle database connection."""
        try:
            logger.info(f"Testing Oracle connection '{self.connection_name}' via direct database connection")
            
            # Test connection to Oracle database
            with oracledb.connect(
                user=self.username,
                password=self.password,
                dsn=self.dsn
            ) as connection:
                with connection.cursor() as cursor:
                    # Test query
                    cursor.execute("SELECT 'Oracle Connection Test' AS status FROM dual")
                    result = cursor.fetchone()
                    
                    if result:
                        return {
                            'success': True,
                            'message': f'Oracle connection successful via direct database connection',
                            'connection_name': self.connection_name,
                            'service_type': 'Oracle Database Direct Connection',
                            'data': {
                                'oracle_available': True,
                                'database_connected': True,
                                'test_result': result[0],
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
                            'error': 'Test query returned no result',
                            'connection_name': self.connection_name
                        }
                
        except oracledb.Error as e:
            logger.error(f"Oracle connection error: {e}")
            return {
                'success': False,
                'error': f'Oracle database error: {str(e)}',
                'error_type': 'OracleError',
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
        """Execute SQL query on Oracle database."""
        try:
            logger.debug(f"Executing Oracle query: {sql[:100]}...")
            
            with oracledb.connect(
                user=self.username,
                password=self.password,
                dsn=self.dsn
            ) as connection:
                with connection.cursor() as cursor:
                    cursor.execute(sql)
                    
                    # Get column names
                    columns = [desc[0] for desc in cursor.description]
                    
                    # Fetch results
                    rows = cursor.fetchall()
                    
                    # Format results
                    formatted_results = []
                    for row in rows:
                        row_dict = {}
                        for i, value in enumerate(row):
                            # Convert datetime objects to strings
                            if isinstance(value, datetime):
                                row_dict[columns[i]] = value.strftime('%Y-%m-%d %H:%M:%S')
                            else:
                                row_dict[columns[i]] = value
                        formatted_results.append(row_dict)
                    
                    # Create formatted text output
                    if formatted_results:
                        result_text = f"Query Results ({len(formatted_results)} rows):\\n"
                        result_text += f"Columns: {', '.join(columns)}\\n\\n"
                        
                        for i, row in enumerate(formatted_results[:10]):  # Limit to 10 rows for display
                            result_text += f"Row {i+1}: {row}\\n"
                        
                        if len(formatted_results) > 10:
                            result_text += f"... and {len(formatted_results) - 10} more rows"
                    else:
                        result_text = "Query executed successfully, no rows returned."
                    
                    return {
                        'success': True,
                        'data': {
                            'content': [{'text': result_text}],
                            'rows': formatted_results,
                            'columns': columns,
                            'row_count': len(formatted_results)
                        },
                        'sql': sql,
                        'service_type': 'Oracle Database Direct Connection'
                    }
                    
        except oracledb.Error as e:
            logger.error(f"Oracle query error: {e}")
            return {
                'success': False,
                'error': f'Oracle database error: {str(e)}',
                'error_type': 'OracleError',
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
        """Get Oracle system statistics."""
        try:
            logger.info("Getting Oracle system statistics via direct database connection")
            
            # Oracle system stats query
            sql = """
            SELECT 
                i.instance_name,
                d.name as database_name,
                i.host_name,
                i.version,
                TO_CHAR(i.startup_time, 'YYYY-MM-DD HH24:MI:SS') as startup_time,
                i.status,
                ROUND((SYSDATE - i.startup_time) * 24 * 60 * 60) as uptime_seconds,
                ROUND(SYSDATE - i.startup_time, 2) as uptime_days
            FROM v$instance i, v$database d
            """
            
            result = self.execute_query(sql)
            
            if result.get('success'):
                return {
                    'success': True,
                    'data': result['data'],
                    'query_type': 'system_stats',
                    'service_type': 'Oracle Database Direct Connection'
                }
            else:
                return result
                
        except Exception as e:
            logger.error(f"Error getting Oracle system stats: {e}")
            return {
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__
            }
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get Oracle database statistics."""
        try:
            logger.info("Getting Oracle database statistics via direct database connection")
            
            # Oracle database stats query
            sql = """
            SELECT 
                (SELECT COUNT(*) FROM v$session WHERE status = 'ACTIVE') as active_sessions,
                (SELECT COUNT(*) FROM v$session) as total_sessions,
                (SELECT ROUND(SUM(bytes)/1024/1024/1024, 2) FROM dba_data_files) as database_size_gb,
                (SELECT COUNT(*) FROM dba_tables WHERE owner = 'ACI') as aci_tables_count,
                (SELECT COUNT(*) FROM dba_tables WHERE owner NOT IN ('SYS','SYSTEM','DBSNMP','SYSMAN','OUTLN','MDSYS','ORDSYS','EXFSYS','DMSYS','WMSYS','CTXSYS','ANONYMOUS','XDB','XS$NULL','OJVMSYS','LBACSYS','ORDDATA','ORDPLUGINS','OLAPSYS','MDDATA','SI_INFORMTN_SCHEMA','FLOWS_FILES','APEX_030200','APEX_PUBLIC_USER','DIP','SPATIAL_CSW_ADMIN_USR','SPATIAL_WFS_ADMIN_USR','PUBLIC')) as user_tables_count
            FROM dual
            """
            
            result = self.execute_query(sql)
            
            if result.get('success'):
                return {
                    'success': True,
                    'data': result['data'],
                    'query_type': 'database_stats',
                    'service_type': 'Oracle Database Direct Connection'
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
        """Get Oracle database uptime."""
        try:
            logger.info("Getting Oracle database uptime via direct database connection")
            
            # Oracle uptime query
            sql = """
            SELECT 
                TO_CHAR(startup_time, 'YYYY-MM-DD HH24:MI:SS') as database_start_time,
                TO_CHAR(SYSDATE, 'YYYY-MM-DD HH24:MI:SS') as current_time,
                ROUND((SYSDATE - startup_time) * 24 * 60 * 60) as uptime_seconds,
                ROUND(SYSDATE - startup_time, 2) as uptime_days,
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
                    'service_type': 'Oracle Database Direct Connection'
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
        """Get Oracle performance metrics."""
        try:
            logger.info("Getting Oracle performance metrics via direct database connection")
            
            # Oracle performance metrics query focusing on ACI schema (as cached by MCP server)
            sql = """
            SELECT 
                t.owner,
                t.table_name,
                NVL(s.num_rows, 0) as num_rows,
                NVL(s.blocks, 0) as blocks,
                NVL(s.avg_row_len, 0) as avg_row_len,
                NVL(TO_CHAR(s.last_analyzed, 'YYYY-MM-DD'), 'Never') as last_analyzed,
                ROUND(NVL(ts.size_mb, 0), 2) as size_mb
            FROM dba_tables t
            LEFT JOIN dba_tab_statistics s ON t.owner = s.owner AND t.table_name = s.table_name
            LEFT JOIN (
                SELECT 
                    owner, 
                    segment_name, 
                    ROUND(SUM(bytes) / 1024 / 1024, 2) as size_mb
                FROM dba_segments 
                WHERE segment_type = 'TABLE' 
                GROUP BY owner, segment_name
            ) ts ON t.owner = ts.owner AND t.table_name = ts.segment_name
            WHERE t.owner = 'ACI'
            ORDER BY ts.size_mb DESC NULLS LAST
            FETCH FIRST 20 ROWS ONLY
            """
            
            result = self.execute_query(sql)
            
            if result.get('success'):
                return {
                    'success': True,
                    'data': result['data'],
                    'query_type': 'performance_metrics',
                    'service_type': 'Oracle Database Direct Connection'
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
        """Get Oracle table sizes."""
        try:
            logger.info("Getting Oracle table sizes via direct database connection")
            
            # Oracle table sizes query focusing on ACI schema (as cached by MCP server)
            sql = """
            SELECT 
                ds.owner,
                ds.segment_name as table_name,
                ds.segment_type,
                ROUND(ds.bytes / 1024 / 1024, 2) as size_mb,
                ds.bytes as size_bytes,
                NVL(dt.num_rows, 0) as num_rows,
                NVL(dt.blocks, 0) as blocks,
                NVL(TO_CHAR(dt.last_analyzed, 'YYYY-MM-DD'), 'Never') as last_analyzed
            FROM dba_segments ds
            LEFT JOIN dba_tables dt ON ds.owner = dt.owner AND ds.segment_name = dt.table_name
            WHERE ds.segment_type = 'TABLE'
            AND ds.owner = 'ACI'
            ORDER BY ds.bytes DESC
            FETCH FIRST 50 ROWS ONLY
            """
            
            result = self.execute_query(sql)
            
            if result.get('success'):
                return {
                    'success': True,
                    'data': {
                        'content': result['data']['content'],
                        'rows': result['data']['rows'],
                        'columns': result['data']['columns'],
                        'row_count': result['data']['row_count'],
                        'oracle_mcp_server': True,
                        'schema_focus': 'ACI (matching Oracle MCP server cache)'
                    },
                    'query_type': 'table_sizes',
                    'service_type': 'Oracle Database Direct Connection'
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
            'oracle_database_available': True,
            'config': {
                'host': self.connection_config.get('host', 'localhost'),
                'port': self.connection_config.get('port', 1521),
                'service_name': self.connection_config.get('service_name', 'XEPDB1'),
                'username': self.connection_config.get('username', 'system'),
                'password_set': bool(self.connection_config.get('password'))
            },
            'mcp_server': 'Oracle Database Direct Connection (same as Oracle MCP Server)',
            'implementation_status': 'Production - Direct Oracle Database Connection',
            'mcp_server_info': {
                'integration_type': 'Direct Database Connection',
                'schema_focus': 'ACI (matching Oracle MCP server)',
                'oracle_mcp_server_running': 'Yes (separate process)',
                'connection_method': 'oracledb library',
                'features': [
                    'Direct Oracle Database Access',
                    'Real-time Query Execution',
                    'Schema Analysis (ACI focus)',
                    'Performance Metrics',
                    'Table Size Analysis',
                    'System Statistics'
                ]
            }
        }
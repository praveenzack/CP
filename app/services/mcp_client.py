import subprocess
import json
import os
import shutil
import logging
import time
from typing import Dict, Any

# Set up module-level logger
logger = logging.getLogger(__name__)

class MCPClient:
    def __init__(self, db_config: Dict[str, str]):
        self.db_config = db_config
        self.connection_string = f"postgresql://{db_config['DB_USER']}:{db_config['DB_PASSWORD']}@{db_config['DB_HOST']}:{db_config['DB_PORT']}/{db_config['DB_NAME']}"
        self.npx_path = self._find_npx()
        
        logger.info(f"MCPClient initialized for database '{db_config['DB_NAME']}' at {db_config['DB_HOST']}:{db_config['DB_PORT']}")
    
    def _find_npx(self):
        """Find npx executable"""
        logger.debug("Searching for npx executable...")
        
        npx_path = shutil.which('npx')
        if npx_path:
            logger.info(f"Found npx at: {npx_path}")
            return npx_path
        
        possible_paths = [
            'npx.cmd',
            r'C:\Program Files\nodejs\npx.cmd',
            r'C:\Program Files (x86)\nodejs\npx.cmd',
            os.path.expanduser(r'~\AppData\Roaming\npm\npx.cmd'),
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                logger.info(f"Found npx at: {path}")
                return path
        
        logger.error("npx not found in any standard locations")
        return None
    
    def execute_query(self, sql: str) -> Dict[str, Any]:
        """Execute SQL query through MCP PostgreSQL server"""
        query_start_time = time.time()
        
        # Log the query (truncate if too long)
        if len(sql) > 200:
            logger.info(f"Executing SQL query on {self.db_config['DB_NAME']}: {sql[:200]}... (truncated)")
        else:
            logger.info(f"Executing SQL query on {self.db_config['DB_NAME']}: {sql}")
        
        if not self.npx_path:
            error_msg = "npx not found. Please install Node.js from https://nodejs.org/"
            logger.error(error_msg)
            return {
                "success": False,
                "error": error_msg,
                "database": self.db_config['DB_NAME']
            }
        
        try:
            # Create MCP request with correct format
            mcp_request = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "query",
                    "arguments": {
                        "sql": sql
                    }
                }
            }
            
            cmd = [
                self.npx_path, 
                '@modelcontextprotocol/server-postgres',
                self.connection_string
            ]
            
            # Log command (hide password in connection string)
            safe_connection_string = self.connection_string.replace(
                f":{self.db_config['DB_PASSWORD']}@", ":***@"
            )
            logger.debug(f"Running MCP command for {self.db_config['DB_NAME']}: {self.npx_path} @modelcontextprotocol/server-postgres {safe_connection_string}")
            
            process_start_time = time.time()
            process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            request_json = json.dumps(mcp_request) + '\n'
            logger.debug(f"Sending MCP request to {self.db_config['DB_NAME']}: {json.dumps(mcp_request, indent=2)}")
            
            # Execute with timeout
            communication_start_time = time.time()
            try:
                stdout, stderr = process.communicate(input=request_json, timeout=30)
                communication_time = time.time() - communication_start_time
                logger.debug(f"Process communication for {self.db_config['DB_NAME']} completed in {communication_time:.2f}s")
            except subprocess.TimeoutExpired:
                process.kill()
                stdout, stderr = process.communicate()
                logger.error(f"MCP process for {self.db_config['DB_NAME']} timed out after 30 seconds")
                return {
                    "success": False,
                    "error": f"MCP server timeout (30s) for database {self.db_config['DB_NAME']}",
                    "execution_time": time.time() - query_start_time,
                    "database": self.db_config['DB_NAME']
                }
            
            process_time = time.time() - process_start_time
            logger.debug(f"Total process time for {self.db_config['DB_NAME']}: {process_time:.2f}s")
            logger.debug(f"Process return code: {process.returncode}")
            
            if stdout:
                logger.debug(f"MCP stdout for {self.db_config['DB_NAME']} (length: {len(stdout)}): {stdout[:500]}...")
            if stderr:
                logger.warning(f"MCP stderr for {self.db_config['DB_NAME']}: {stderr}")
            
            if process.returncode != 0:
                error_msg = f"MCP server failed for database {self.db_config['DB_NAME']} (exit code: {process.returncode})"
                logger.error(f"{error_msg}. stderr: {stderr}")
                return {
                    "success": False,
                    "error": error_msg,
                    "details": stderr.strip() if stderr else "No error details",
                    "execution_time": time.time() - query_start_time,
                    "database": self.db_config['DB_NAME']
                }
            
            # Parse response
            if stdout:
                try:
                    response_parse_start = time.time()
                    for line in stdout.strip().split('\n'):
                        if line.strip():
                            response = json.loads(line)
                            response_parse_time = time.time() - response_parse_start
                            logger.debug(f"Response parsed for {self.db_config['DB_NAME']} in {response_parse_time:.3f}s")
                            
                            if "result" in response:
                                total_time = time.time() - query_start_time
                                logger.info(f"Query executed successfully on {self.db_config['DB_NAME']} in {total_time:.2f}s")
                                
                                # Log result summary
                                result = response["result"]
                                if isinstance(result, dict) and "content" in result:
                                    content = result["content"]
                                    if isinstance(content, list):
                                        logger.info(f"Query on {self.db_config['DB_NAME']} returned {len(content)} rows")
                                    else:
                                        logger.info(f"Query result type for {self.db_config['DB_NAME']}: {type(content)}")
                                
                                return {
                                    "success": True, 
                                    "data": result,
                                    "execution_time": total_time,
                                    "database": self.db_config['DB_NAME']
                                }
                            elif "error" in response:
                                error_info = response["error"]
                                logger.error(f"MCP query error on {self.db_config['DB_NAME']}: {error_info}")
                                return {
                                    "success": False, 
                                    "error": error_info.get("message", "MCP query error"),
                                    "error_code": error_info.get("code"),
                                    "sql": sql,
                                    "execution_time": time.time() - query_start_time,
                                    "database": self.db_config['DB_NAME']
                                }
                except json.JSONDecodeError as e:
                    logger.error(f"JSON decode error for {self.db_config['DB_NAME']}: {str(e)}")
                    logger.debug(f"Raw stdout: {stdout}")
                    return {
                        "success": False, 
                        "error": f"JSON decode error: {str(e)}", 
                        "raw_output": stdout[:1000],  # Limit output size
                        "execution_time": time.time() - query_start_time,
                        "database": self.db_config['DB_NAME']
                    }
            
            logger.warning(f"No response from MCP server for {self.db_config['DB_NAME']}")
            return {
                "success": False, 
                "error": f"No response from MCP server for database {self.db_config['DB_NAME']}",
                "execution_time": time.time() - query_start_time,
                "database": self.db_config['DB_NAME']
            }
            
        except subprocess.TimeoutExpired:
            logger.error(f"MCP server timeout during execution for {self.db_config['DB_NAME']}")
            return {
                "success": False, 
                "error": f"MCP server timeout (30s) for database {self.db_config['DB_NAME']}",
                "execution_time": time.time() - query_start_time,
                "database": self.db_config['DB_NAME']
            }
        except Exception as e:
            total_time = time.time() - query_start_time
            logger.error(f"MCP client error for {self.db_config['DB_NAME']} after {total_time:.2f}s: {str(e)}")
            return {
                "success": False, 
                "error": f"MCP client error for database {self.db_config['DB_NAME']}: {str(e)}",
                "execution_time": total_time,
                "database": self.db_config['DB_NAME']
            }
    
    def test_connection(self) -> Dict[str, Any]:
        """Test database connection to upfadmin"""
        logger.info(f"Testing database connection to {self.db_config['DB_NAME']}...")
        
        sql = f"""
        SELECT 
            'MCP Connection to {self.db_config['DB_NAME']} database successful' as status,
            current_database() as database_name,
            current_user as current_user,
            version() as db_version,
            current_timestamp as connected_at
        """
        
        result = self.execute_query(sql)
        
        # Add connection info for diagnostics
        if result.get("success"):
            result["connection_method"] = "Model Context Protocol (MCP)"
            result["mcp_server"] = "@modelcontextprotocol/server-postgres"
            result["target_database"] = self.db_config['DB_NAME']
            logger.info(f"Database connection test to {self.db_config['DB_NAME']} successful")
        else:
            logger.error(f"Database connection test to {self.db_config['DB_NAME']} failed: {result.get('error')}")
        
        return result
    
    def get_performance_metrics(self, start_time: str = None, end_time: str = None) -> Dict[str, Any]:
        """Get performance metrics from upfadmin database with fallback"""
        logger.info(f"Getting performance metrics from {self.db_config['DB_NAME']} database...")
        
        # First try the full query
        sql = f"""
        SELECT 
            schemaname,
            tablename,
            n_live_tup as live_tuples,
            n_dead_tup as dead_tuples,
            seq_scan as sequential_scans,
            seq_tup_read as sequential_tuples_read,
            idx_scan as index_scans,
            idx_tup_fetch as index_tuples_fetched,
            n_tup_ins as inserts,
            n_tup_upd as updates,
            n_tup_del as deletes,
            last_vacuum,
            last_autovacuum,
            last_analyze,
            last_autoanalyze,
            '{self.db_config['DB_NAME']}' as source_database
        FROM pg_stat_user_tables 
        WHERE schemaname NOT IN ('information_schema', 'pg_catalog')
        ORDER BY n_live_tup DESC 
        LIMIT 15
        """
        
        result = self.execute_query(sql)
        
        # If that fails, try a simpler query
        if not result.get("success"):
            logger.warning(f"Full performance metrics query failed for {self.db_config['DB_NAME']}: {result.get('error')}")
            logger.info(f"Trying simplified performance metrics query for {self.db_config['DB_NAME']}...")
            
            simple_sql = f"""
            SELECT 
                schemaname,
                tablename,
                n_live_tup as live_tuples,
                seq_scan as sequential_scans,
                idx_scan as index_scans,
                '{self.db_config['DB_NAME']}' as source_database
            FROM pg_stat_user_tables 
            ORDER BY n_live_tup DESC 
            LIMIT 10
            """
            
            result = self.execute_query(simple_sql)
            
            # If even that fails, try the most basic query
            if not result.get("success"):
                logger.warning(f"Simplified performance metrics query failed for {self.db_config['DB_NAME']}: {result.get('error')}")
                logger.info(f"Trying basic table list for {self.db_config['DB_NAME']}...")
                
                basic_sql = f"""
                SELECT 
                    schemaname,
                    tablename,
                    '{self.db_config['DB_NAME']}' as source_database
                FROM pg_tables 
                WHERE schemaname NOT IN ('information_schema', 'pg_catalog')
                LIMIT 5
                """
                
                result = self.execute_query(basic_sql)
        
        if result.get("success"):
            logger.info(f"Performance metrics retrieved successfully from {self.db_config['DB_NAME']}")
        else:
            logger.error(f"All performance metrics queries failed for {self.db_config['DB_NAME']}: {result.get('error')}")
        
        return result
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get system statistics from upfadmin database including accurate uptime"""
        logger.info(f"Getting system statistics from {self.db_config['DB_NAME']} database...")
        
        sql = f"""
        SELECT 
            current_database() as database_name,
            current_user as current_user,
            session_user as session_user,
            inet_server_addr() as server_address,
            inet_server_port() as server_port,
            pg_postmaster_start_time() as server_start_time,
            pg_postmaster_start_time() as database_start_time,
            NOW() as current_time,
            NOW() - pg_postmaster_start_time() as uptime,
            EXTRACT(EPOCH FROM (NOW() - pg_postmaster_start_time())) as uptime_seconds,
            pg_is_in_recovery() as in_recovery,
            pg_database_size(current_database()) as database_size_bytes,
            pg_size_pretty(pg_database_size(current_database())) as database_size_pretty,
            '{self.db_config['DB_NAME']}' as target_database
        """
        
        result = self.execute_query(sql)
        if result.get("success"):
            logger.info(f"System statistics retrieved successfully from {self.db_config['DB_NAME']}")
        else:
            logger.error(f"Failed to get system statistics from {self.db_config['DB_NAME']}: {result.get('error')}")
        
        return result
    
    def get_database_uptime(self) -> Dict[str, Any]:
        """Get specific database uptime information using the recommended query"""
        logger.info(f"Getting database uptime for {self.db_config['DB_NAME']}...")
        
        sql = """
        SELECT 
            pg_postmaster_start_time() AS database_start_time, 
            NOW() AS current_time, 
            NOW() - pg_postmaster_start_time() AS uptime,
            EXTRACT(EPOCH FROM (NOW() - pg_postmaster_start_time())) AS uptime_seconds,
            EXTRACT(DAYS FROM (NOW() - pg_postmaster_start_time())) AS uptime_days,
            EXTRACT(HOURS FROM (NOW() - pg_postmaster_start_time())) AS uptime_hours,
            EXTRACT(MINUTES FROM (NOW() - pg_postmaster_start_time())) AS uptime_minutes
        """
        
        result = self.execute_query(sql)
        if result.get("success"):
            logger.info(f"Database uptime retrieved successfully from {self.db_config['DB_NAME']}")
        else:
            logger.error(f"Failed to get database uptime from {self.db_config['DB_NAME']}: {result.get('error')}")
        
        return result
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get database-level statistics from upfladmin"""
        logger.info(f"Getting database statistics from {self.db_config['DB_NAME']}...")
        
        sql = f"""
        SELECT 
            datname as database_name,
            numbackends as active_connections,
            xact_commit as committed_transactions,
            xact_rollback as rolled_back_transactions,
            blks_read as blocks_read_from_disk,
            blks_hit as blocks_hit_in_cache,
            tup_returned as tuples_returned,
            tup_fetched as tuples_fetched,
            tup_inserted as tuples_inserted,
            tup_updated as tuples_updated,
            tup_deleted as tuples_deleted,
            CASE 
                WHEN (blks_read + blks_hit) > 0 
                THEN ROUND((blks_hit::numeric / (blks_read + blks_hit)::numeric) * 100, 2)
                ELSE 0 
            END as cache_hit_ratio_percent,
            '{self.db_config['DB_NAME']}' as target_database
        FROM pg_stat_database 
        WHERE datname = '{self.db_config['DB_NAME']}'
        """
        
        result = self.execute_query(sql)
        if result.get("success"):
            logger.info(f"Database statistics retrieved successfully from {self.db_config['DB_NAME']}")
        else:
            logger.error(f"Failed to get database statistics from {self.db_config['DB_NAME']}: {result.get('error')}")
        
        return result
    
    def get_slow_queries(self) -> Dict[str, Any]:
        """Get slow queries if pg_stat_statements is available in upfadmin"""
        logger.info(f"Checking for slow queries extension in {self.db_config['DB_NAME']}...")
        
        sql = f"""
        SELECT 
            CASE 
                WHEN EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'pg_stat_statements') 
                THEN 'pg_stat_statements available in {self.db_config['DB_NAME']}'
                ELSE 'pg_stat_statements not installed in {self.db_config['DB_NAME']}'
            END as extension_status,
            current_timestamp as checked_at,
            '{self.db_config['DB_NAME']}' as target_database
        """
        
        result = self.execute_query(sql)
        if result.get("success"):
            logger.info(f"Slow queries check completed for {self.db_config['DB_NAME']}")
        else:
            logger.error(f"Failed to check slow queries for {self.db_config['DB_NAME']}: {result.get('error')}")
        
        return result
    
    def get_table_sizes(self) -> Dict[str, Any]:
        """Get table sizes from upfadmin database"""
        logger.info(f"Getting table sizes from {self.db_config['DB_NAME']} database...")
        
        sql = f"""
        SELECT 
            schemaname,
            tablename,
            pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as total_size,
            pg_size_pretty(pg_relation_size(schemaname||'.'||tablename)) as table_size,
            pg_total_relation_size(schemaname||'.'||tablename) as total_size_bytes,
            '{self.db_config['DB_NAME']}' as source_database
        FROM pg_tables 
        WHERE schemaname NOT IN ('information_schema', 'pg_catalog')
        ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
        LIMIT 10
        """
        
        result = self.execute_query(sql)
        if result.get("success"):
            logger.info(f"Table sizes retrieved successfully from {self.db_config['DB_NAME']}")
        else:
            logger.error(f"Failed to get table sizes from {self.db_config['DB_NAME']}: {result.get('error')}")
        
        return result
    
    def execute_simple_query(self, sql: str) -> Dict[str, Any]:
        """Execute a simple query for debugging purposes on upfadmin"""
        logger.info(f"Executing simple debug query on {self.db_config['DB_NAME']}: {sql}")
        return self.execute_query(sql)
    
    def get_connection_info(self) -> Dict[str, Any]:
        """Get connection information for debugging upfadmin connection"""
        return {
            "connection_string_safe": self.connection_string.replace(
                f":{self.db_config['DB_PASSWORD']}@", ":***@"
            ),
            "npx_path": self.npx_path,
            "npx_available": self.npx_path is not None,
            "config": {
                "host": self.db_config['DB_HOST'],
                "port": self.db_config['DB_PORT'],
                "database": self.db_config['DB_NAME'],
                "user": self.db_config['DB_USER'],
                "password_set": bool(self.db_config.get('DB_PASSWORD'))
            },
            "target_database": self.db_config['DB_NAME']
        }
import time
import logging
from datetime import datetime
from flask import Blueprint, render_template, request, jsonify, current_app

from app.services.mcp_client import MCPClient
# Fix the import - use the service we created
from app.services.claude_service import get_claude_service

logger = logging.getLogger(__name__)

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')

@reports_bp.route('/')
def index():
    """Main reports page"""
    return render_template('reports.html')

@reports_bp.route('/analyze', methods=['POST'])
def analyze():
    """Analyze database performance using Claude AI"""
    start_time = time.time()
    logger.info("Starting performance analysis for upfadmin database")
    
    try:
        data = request.get_json()
        question = data.get('question', 'What are the current performance issues and recommendations for my upfadmin database?')
        
        # Get database configuration
        db_config = {
            'DB_HOST': current_app.config.get('DB_HOST'),
            'DB_PORT': current_app.config.get('DB_PORT'),
            'DB_NAME': current_app.config.get('DB_NAME'),  # upfadmin
            'DB_USER': current_app.config.get('DB_USER'),
            'DB_PASSWORD': current_app.config.get('DB_PASSWORD')
        }
        
        # Check for missing database configs
        missing_db_configs = [k for k, v in db_config.items() if not v]
        if missing_db_configs:
            logger.error(f"Missing database configuration for upfadmin analysis: {missing_db_configs}")
            return jsonify({
                "success": False,
                "error": f"Missing database configuration for upfadmin: {', '.join(missing_db_configs)}",
                "database": "upfadmin"
            }), 500
        
        logger.info(f"Connecting to upfadmin database for analysis at {db_config['DB_HOST']}:{db_config['DB_PORT']}")
        
        # Create MCP client and gather metrics
        client = MCPClient(db_config)
        logger.info("MCP client created for upfadmin analysis")
        
        # Gather comprehensive metrics
        metrics = {}
        successful_metrics = []
        failed_metrics = []
        
        # Get system stats
        metric_start = time.time()
        logger.info("Getting system stats for upfadmin analysis...")
        system_result = client.get_system_stats()
        metric_time = time.time() - metric_start
        logger.info(f"System stats for upfadmin completed in {metric_time:.2f}s")
        
        if system_result.get("success"):
            metrics["system_stats"] = system_result
            successful_metrics.append("system_stats")
        else:
            logger.warning(f"System stats for upfadmin analysis failed: {system_result.get('error')}")
            failed_metrics.append(f"system_stats: {system_result.get('error')}")
            metrics["system_stats"] = system_result
        
        # Get database stats
        metric_start = time.time()
        logger.info("Getting database stats for upfadmin analysis...")
        db_stats_result = client.get_database_stats()
        metric_time = time.time() - metric_start
        logger.info(f"Database stats for upfadmin completed in {metric_time:.2f}s")
        
        if db_stats_result.get("success"):
            metrics["database_stats"] = db_stats_result
            successful_metrics.append("database_stats")
        else:
            logger.warning(f"Database stats for upfadmin analysis failed: {db_stats_result.get('error')}")
            failed_metrics.append(f"database_stats: {db_stats_result.get('error')}")
            metrics["database_stats"] = db_stats_result
        
        # Get performance metrics
        metric_start = time.time()
        logger.info("Getting performance metrics for upfadmin analysis...")
        performance_result = client.get_performance_metrics()
        metric_time = time.time() - metric_start
        logger.info(f"Performance metrics for upfadmin completed in {metric_time:.2f}s")
        
        if performance_result.get("success"):
            metrics["performance_metrics"] = performance_result
            successful_metrics.append("performance_metrics")
        else:
            logger.warning(f"Performance metrics for upfadmin analysis failed: {performance_result.get('error')}")
            failed_metrics.append(f"performance_metrics: {performance_result.get('error')}")
            metrics["performance_metrics"] = performance_result
        
        # Get table sizes
        metric_start = time.time()
        logger.info("Getting table sizes for upfadmin analysis...")
        table_sizes_result = client.get_table_sizes()
        metric_time = time.time() - metric_start
        logger.info(f"Table sizes for upfadmin completed in {metric_time:.2f}s")
        
        if table_sizes_result.get("success"):
            metrics["table_sizes"] = table_sizes_result
            successful_metrics.append("table_sizes")
        else:
            logger.warning(f"Table sizes for upfladmin analysis failed: {table_sizes_result.get('error')}")
            failed_metrics.append(f"table_sizes: {table_sizes_result.get('error')}")
            metrics["table_sizes"] = table_sizes_result
        
        # Get database uptime
        metric_start = time.time()
        logger.info("Getting database uptime for upfadmin analysis...")
        uptime_result = client.get_database_uptime()
        metric_time = time.time() - metric_start
        logger.info(f"Database uptime for upfadmin completed in {metric_time:.2f}s")
        
        if uptime_result.get("success"):
            metrics["database_uptime"] = uptime_result
            successful_metrics.append("database_uptime")
        else:
            logger.warning(f"Database uptime for upfladmin analysis failed: {uptime_result.get('error')}")
            failed_metrics.append(f"database_uptime: {uptime_result.get('error')}")
            metrics["database_uptime"] = uptime_result
        
        # Use Claude for analysis if we have any successful metrics
        if successful_metrics:
            logger.info(f"Analyzing upfadmin performance with Claude AI using {len(successful_metrics)} successful metrics")
            
            try:
                # Get Claude service and analyze
                claude_service = get_claude_service()
                claude_result = claude_service.analyze_database_performance(question, metrics)
                
                if claude_result["success"]:
                    analysis_time = time.time() - start_time
                    logger.info(f"upfadmin performance analysis completed successfully in {analysis_time:.2f}s")
                    
                    return jsonify({
                        "success": True,
                        "analysis": claude_result["analysis"],
                        "question": question,
                        "system_stats": metrics.get("system_stats"),
                        "database_stats": metrics.get("database_stats"),
                        "performance_data": metrics.get("performance_metrics"),
                        "table_sizes": metrics.get("table_sizes"),
                        "database_uptime": metrics.get("database_uptime"),
                        "execution_time": analysis_time,
                        "successful_metrics": successful_metrics,
                        "failed_metrics": failed_metrics,
                        "claude_usage": claude_result.get("usage"),
                        "database": "upfadmin"
                    })
                else:
                    logger.error(f"Claude analysis failed for upfadmin: {claude_result['error']}")
                    return jsonify({
                        "success": False,
                        "error": f"Claude analysis failed for upfadmin: {claude_result['error']}",
                        "system_stats": metrics.get("system_stats"),
                        "database_stats": metrics.get("database_stats"),
                        "performance_data": metrics.get("performance_metrics"),
                        "table_sizes": metrics.get("table_sizes"),
                        "database_uptime": metrics.get("database_uptime"),
                        "execution_time": time.time() - start_time,
                        "successful_metrics": successful_metrics,
                        "failed_metrics": failed_metrics,
                        "database": "upfadmin"
                    }), 500
                    
            except Exception as claude_error:
                logger.error(f"Claude service error for upfadmin analysis: {str(claude_error)}")
                return jsonify({
                    "success": False,
                    "error": f"Claude AI service error for upfadmin: {str(claude_error)}",
                    "system_stats": metrics.get("system_stats"),
                    "database_stats": metrics.get("database_stats"),
                    "performance_data": metrics.get("performance_metrics"),
                    "table_sizes": metrics.get("table_sizes"),
                    "database_uptime": metrics.get("database_uptime"),
                    "execution_time": time.time() - start_time,
                    "successful_metrics": successful_metrics,
                    "failed_metrics": failed_metrics,
                    "database": "upfadmin"
                }), 500
        else:
            return jsonify({
                "success": False,
                "error": "All database metrics failed for upfadmin analysis",
                "failed_metrics": failed_metrics,
                "execution_time": time.time() - start_time,
                "debug_data": metrics,
                "database": "upfladmin"
            }), 500
        
    except Exception as e:
        total_time = time.time() - start_time
        logger.error(f"upfadmin analysis error after {total_time:.2f}s: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Analysis failed for upfadmin database: {str(e)}",
            "error_type": type(e).__name__,
            "execution_time": total_time,
            "database": "upfladmin"
        }), 500

@reports_bp.route('/quick-metrics', methods=['POST'])
def quick_metrics():
    """Get quick database metrics from upfadmin"""
    start_time = time.time()
    logger.info("Getting quick metrics for upfadmin database")
    
    try:
        # Get database configuration
        db_config = {
            'DB_HOST': current_app.config.get('DB_HOST'),
            'DB_PORT': current_app.config.get('DB_PORT'),
            'DB_NAME': current_app.config.get('DB_NAME'),  # upfadmin
            'DB_USER': current_app.config.get('DB_USER'),
            'DB_PASSWORD': current_app.config.get('DB_PASSWORD')
        }
        
        # Check for missing database configs
        missing_db_configs = [k for k, v in db_config.items() if not v]
        if missing_db_configs:
            logger.error(f"Missing database configuration for upfadmin quick metrics: {missing_db_configs}")
            return jsonify({
                "success": False,
                "error": f"Missing database configuration for upfadmin: {', '.join(missing_db_configs)}",
                "database": "upfadmin"
            }), 500
        
        logger.info(f"Connecting to upfadmin database for quick metrics at {db_config['DB_HOST']}:{db_config['DB_PORT']}")
        
        # Create MCP client
        client = MCPClient(db_config)
        logger.info("MCP client created for upfadmin quick metrics")
        
        # Get essential metrics
        metrics = {}
        successful_metrics = []
        failed_metrics = []
        
        # System stats
        metric_start = time.time()
        logger.info("Getting system stats for upfadmin quick metrics...")
        system_result = client.get_system_stats()
        metric_time = time.time() - metric_start
        logger.info(f"System stats for upfadmin completed in {metric_time:.2f}s")
        
        if system_result.get("success"):
            metrics["system_stats"] = system_result
            successful_metrics.append("system_stats")
        else:
            logger.warning(f"System stats for upfadmin quick metrics failed: {system_result.get('error')}")
            failed_metrics.append(f"system_stats: {system_result.get('error')}")
            metrics["system_stats"] = system_result
        
        # Database stats
        metric_start = time.time()
        logger.info("Getting database stats for upfadmin quick metrics...")
        db_stats_result = client.get_database_stats()
        metric_time = time.time() - metric_start
        logger.info(f"Database stats for upfadmin completed in {metric_time:.2f}s")
        
        if db_stats_result.get("success"):
            metrics["database_stats"] = db_stats_result
            successful_metrics.append("database_stats")
        else:
            logger.warning(f"Database stats for upfladmin quick metrics failed: {db_stats_result.get('error')}")
            failed_metrics.append(f"database_stats: {db_stats_result.get('error')}")
            metrics["database_stats"] = db_stats_result
        
        # Database uptime
        metric_start = time.time()
        logger.info("Getting database uptime for upfadmin quick metrics...")
        uptime_result = client.get_database_uptime()
        metric_time = time.time() - metric_start
        logger.info(f"Database uptime for upfadmin completed in {metric_time:.2f}s")
        
        if uptime_result.get("success"):
            metrics["database_uptime"] = uptime_result
            successful_metrics.append("database_uptime")
        else:
            logger.warning(f"Database uptime for upfladmin quick metrics failed: {uptime_result.get('error')}")
            failed_metrics.append(f"database_uptime: {uptime_result.get('error')}")
            metrics["database_uptime"] = uptime_result
        
        # Add metadata
        metrics["timestamp"] = datetime.now().isoformat()
        metrics["metric_type"] = "quick_metrics"
        metrics["target_database"] = "upfadmin"
        
        total_time = time.time() - start_time
        logger.info(f"Quick metrics for upfadmin completed in {total_time:.2f}s")
        logger.info(f"Successful quick metrics for upfadmin: {successful_metrics}")
        if failed_metrics:
            logger.warning(f"Failed quick metrics for upfadmin: {failed_metrics}")
        
        # Return success if at least some metrics worked
        if successful_metrics:
            return jsonify({
                "success": True,
                "data": metrics,
                "execution_time": total_time,
                "successful_metrics": successful_metrics,
                "failed_metrics": failed_metrics,
                "partial_success": len(failed_metrics) > 0,
                "message": f"Quick metrics completed for upfadmin database with {len(successful_metrics)} successful metrics",
                "database": "upfadmin"
            })
        else:
            return jsonify({
                "success": False,
                "error": "All quick metrics failed for upfadmin database",
                "failed_metrics": failed_metrics,
                "execution_time": total_time,
                "debug_data": metrics,
                "database": "upfladmin"
            }), 500
        
    except Exception as e:
        total_time = time.time() - start_time
        logger.error(f"Quick metrics error for upfadmin after {total_time:.2f}s: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Quick metrics failed for upfadmin database: {str(e)}",
            "error_type": type(e).__name__,
            "execution_time": total_time,
            "database": "upfladmin"
        }), 500

@reports_bp.route('/table-analysis', methods=['POST'])
def table_analysis():
    """Get detailed table analysis from upfadmin database"""
    start_time = time.time()
    logger.info("Starting table analysis for upfadmin database")
    
    try:
        # Get database configuration
        db_config = {
            'DB_HOST': current_app.config.get('DB_HOST'),
            'DB_PORT': current_app.config.get('DB_PORT'),
            'DB_NAME': current_app.config.get('DB_NAME'),  # upfadmin
            'DB_USER': current_app.config.get('DB_USER'),
            'DB_PASSWORD': current_app.config.get('DB_PASSWORD')
        }
        
        # Check for missing database configs
        missing_db_configs = [k for k, v in db_config.items() if not v]
        if missing_db_configs:
            logger.error(f"Missing database configuration for upfadmin table analysis: {missing_db_configs}")
            return jsonify({
                "success": False,
                "error": f"Missing database configuration for upfadmin: {', '.join(missing_db_configs)}",
                "database": "upfadmin"
            }), 500
        
        logger.info(f"Connecting to upfadmin database for table analysis at {db_config['DB_HOST']}:{db_config['DB_PORT']}")
        
        # Create MCP client
        client = MCPClient(db_config)
        logger.info("MCP client created for upfadmin table analysis")
        
        # Get table information from upfadmin
        metrics = {}
        successful_metrics = []
        failed_metrics = []
        
        # Get performance metrics (includes table stats)
        metric_start = time.time()
        logger.info("Getting performance metrics for upfadmin table analysis...")
        performance_result = client.get_performance_metrics()
        metric_time = time.time() - metric_start
        logger.info(f"Performance metrics for upfadmin completed in {metric_time:.2f}s")
        
        if performance_result.get("success"):
            metrics["performance_metrics"] = performance_result
            successful_metrics.append("performance_metrics")
        else:
            logger.warning(f"Performance metrics for upfadmin table analysis failed: {performance_result.get('error')}")
            failed_metrics.append(f"performance_metrics: {performance_result.get('error')}")
            metrics["performance_metrics"] = performance_result
        
        # Get table sizes
        metric_start = time.time()
        logger.info("Getting table sizes for upfadmin...")
        table_sizes_result = client.get_table_sizes()
        metric_time = time.time() - metric_start
        logger.info(f"Table sizes for upfadmin completed in {metric_time:.2f}s")
        
        if table_sizes_result.get("success"):
            metrics["table_sizes"] = table_sizes_result
            successful_metrics.append("table_sizes")
        else:
            logger.warning(f"Table sizes for upfladmin failed: {table_sizes_result.get('error')}")
            failed_metrics.append(f"table_sizes: {table_sizes_result.get('error')}")
            metrics["table_sizes"] = table_sizes_result
        
        # Get database stats for context
        metric_start = time.time()
        logger.info("Getting database stats for upfladmin table analysis...")
        db_stats_result = client.get_database_stats()
        metric_time = time.time() - metric_start
        logger.info(f"Database stats for upfladmin completed in {metric_time:.2f}s")
        
        if db_stats_result.get("success"):
            metrics["database_stats"] = db_stats_result
            successful_metrics.append("database_stats")
        else:
            logger.warning(f"Database stats for upfladmin table analysis failed: {db_stats_result.get('error')}")
            failed_metrics.append(f"database_stats: {db_stats_result.get('error')}")
            metrics["database_stats"] = db_stats_result
        
        # Add metadata
        metrics["timestamp"] = datetime.now().isoformat()
        metrics["analysis_type"] = "table_analysis"
        metrics["target_database"] = "upfadmin"
        
        total_time = time.time() - start_time
        logger.info(f"Table analysis for upfladmin completed in {total_time:.2f}s")
        logger.info(f"Successful table metrics for upfladmin: {successful_metrics}")
        if failed_metrics:
            logger.warning(f"Failed table metrics for upfladmin: {failed_metrics}")
        
        # Return success if at least some metrics worked
        if successful_metrics:
            return jsonify({
                "success": True,
                "data": metrics,
                "execution_time": total_time,
                "successful_metrics": successful_metrics,
                "failed_metrics": failed_metrics,
                "partial_success": len(failed_metrics) > 0,
                "message": f"Table analysis completed for upfladmin database with {len(successful_metrics)} successful metrics",
                "database": "upfladmin"
            })
        else:
            return jsonify({
                "success": False,
                "error": "All table analysis metrics failed for upfladmin database",
                "failed_metrics": failed_metrics,
                "execution_time": total_time,
                "debug_data": metrics,
                "database": "upfladmin"
            }), 500
        
    except Exception as e:
        total_time = time.time() - start_time
        logger.error(f"Table analysis error for upfladmin after {total_time:.2f}s: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Table analysis failed for upfladmin database: {str(e)}",
            "error_type": type(e).__name__,
            "execution_time": total_time,
            "database": "upfladmin"
        }), 500

@reports_bp.route('/debug-table-analysis', methods=['GET'])
def debug_table_analysis():
    """Debug endpoint to test table analysis functionality"""
    try:
        logger.info("Debug table analysis endpoint called for upfladmin")
        
        db_config = {
            'DB_HOST': current_app.config.get('DB_HOST'),
            'DB_PORT': current_app.config.get('DB_PORT'),
            'DB_NAME': current_app.config.get('DB_NAME'),
            'DB_USER': current_app.config.get('DB_USER'),
            'DB_PASSWORD': current_app.config.get('DB_PASSWORD')
        }
        
        # Check configs
        missing_configs = [k for k, v in db_config.items() if not v]
        if missing_configs:
            return jsonify({
                "success": False,
                "error": f"Missing database configuration: {missing_configs}",
                "config_check": "FAILED"
            })
        
        # Test MCP client creation
        try:
            client = MCPClient(db_config)
            client_status = "SUCCESS"
        except Exception as e:
            return jsonify({
                "success": False,
                "error": f"Failed to create MCP client: {str(e)}",
                "config_check": "PASSED",
                "client_check": "FAILED"
            })
        
        # Test simple query
        try:
            simple_result = client.execute_query("SELECT current_database() as db_name, current_user")
            simple_status = "SUCCESS" if simple_result.get("success") else f"FAILED: {simple_result.get('error')}"
        except Exception as e:
            simple_status = f"FAILED: {str(e)}"
        
        # Test table sizes query
        try:
            table_result = client.get_table_sizes()
            table_status = "SUCCESS" if table_result.get("success") else f"FAILED: {table_result.get('error')}"
        except Exception as e:
            table_status = f"FAILED: {str(e)}"
        
        return jsonify({
            "success": True,
            "debug_info": {
                "database": db_config['DB_NAME'],
                "host": db_config['DB_HOST'],
                "port": db_config['DB_PORT'],
                "user": db_config['DB_USER'],
                "config_check": "PASSED",
                "client_check": client_status,
                "simple_query_check": simple_status,
                "table_sizes_check": table_status,
                "simple_query_result": simple_result if 'simple_result' in locals() else None,
                "table_sizes_result": table_result if 'table_result' in locals() else None
            }
        })
        
    except Exception as e:
        logger.error(f"Debug table analysis error: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Debug failed: {str(e)}",
            "error_type": type(e).__name__
        }), 500
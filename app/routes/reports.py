import time
import logging
from datetime import datetime
from flask import Blueprint, render_template, request, jsonify, current_app, session

from app.services.database_factory import get_database_service
from app.services.claude_service import get_claude_service
from app.services.session_manager import SessionManager
from app.models.workspace import workspace_manager

logger = logging.getLogger(__name__)

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')


def get_current_workspace_service():
    """Get database service for current workspace from session."""
    service = get_database_service(session=session)
    if not service:
        current_workspace_id = session.get('current_workspace_id')
        if current_workspace_id:
            workspace = workspace_manager.get_workspace(current_workspace_id)
            if workspace:
                raise ValueError(f"Cannot create database service for workspace '{workspace.name}'. Check workspace configuration.")
            else:
                raise ValueError(f"Workspace with ID {current_workspace_id} not found.")
        else:
            raise ValueError("No workspace selected. Please select a workspace first.")
    return service


def get_workspace_info():
    """Get current workspace information from session."""
    return SessionManager.get_workspace_info()

@reports_bp.route('/')
def index():
    """Main reports page with workspace context"""
    workspace_info = get_workspace_info()
    return render_template('reports.html', workspace_info=workspace_info)

@reports_bp.route('/analyze', methods=['POST'])
def analyze():
    """Analyze database performance using Claude AI"""
    start_time = time.time()
    
    try:
        # Get current workspace service
        service = get_current_workspace_service()
        workspace_info = get_workspace_info()
        
        if not workspace_info:
            return jsonify({
                "success": False,
                "error": "No workspace selected. Please select a workspace first.",
                "workspace_required": True
            }), 400
        
        logger.info(f"Starting performance analysis for {workspace_info['name']} ({workspace_info['database_type']}) database")
        
        data = request.get_json()
        default_question = f"What are the current performance issues and recommendations for my {workspace_info['name']} {workspace_info['database_type']} database?"
        question = data.get('question', default_question)
        
        # Gather comprehensive metrics using workspace service
        metrics = {}
        successful_metrics = []
        failed_metrics = []
        
        # Get system stats
        metric_start = time.time()
        logger.info(f"Getting system stats for {workspace_info['name']} analysis...")
        system_result = service.get_system_stats()
        metric_time = time.time() - metric_start
        logger.info(f"System stats for {workspace_info['name']} completed in {metric_time:.2f}s")
        
        if system_result.get("success"):
            metrics["system_stats"] = system_result
            successful_metrics.append("system_stats")
        else:
            logger.warning(f"System stats for {workspace_info['name']} analysis failed: {system_result.get('error')}")
            failed_metrics.append(f"system_stats: {system_result.get('error')}")
            metrics["system_stats"] = system_result
        
        # Get database stats
        metric_start = time.time()
        logger.info(f"Getting database stats for {workspace_info['name']} analysis...")
        db_stats_result = service.get_database_stats()
        metric_time = time.time() - metric_start
        logger.info(f"Database stats for {workspace_info['name']} completed in {metric_time:.2f}s")
        
        if db_stats_result.get("success"):
            metrics["database_stats"] = db_stats_result
            successful_metrics.append("database_stats")
        else:
            logger.warning(f"Database stats for {workspace_info['name']} analysis failed: {db_stats_result.get('error')}")
            failed_metrics.append(f"database_stats: {db_stats_result.get('error')}")
            metrics["database_stats"] = db_stats_result
        
        # Get performance metrics
        metric_start = time.time()
        logger.info(f"Getting performance metrics for {workspace_info['name']} analysis...")
        performance_result = service.get_performance_metrics()
        metric_time = time.time() - metric_start
        logger.info(f"Performance metrics for {workspace_info['name']} completed in {metric_time:.2f}s")
        
        if performance_result.get("success"):
            metrics["performance_metrics"] = performance_result
            successful_metrics.append("performance_metrics")
        else:
            logger.warning(f"Performance metrics for {workspace_info['name']} analysis failed: {performance_result.get('error')}")
            failed_metrics.append(f"performance_metrics: {performance_result.get('error')}")
            metrics["performance_metrics"] = performance_result
        
        # Get table sizes
        metric_start = time.time()
        logger.info(f"Getting table sizes for {workspace_info['name']} analysis...")
        table_sizes_result = service.get_table_sizes()
        metric_time = time.time() - metric_start
        logger.info(f"Table sizes for {workspace_info['name']} completed in {metric_time:.2f}s")
        
        if table_sizes_result.get("success"):
            metrics["table_sizes"] = table_sizes_result
            successful_metrics.append("table_sizes")
        else:
            logger.warning(f"Table sizes for {workspace_info['name']} analysis failed: {table_sizes_result.get('error')}")
            failed_metrics.append(f"table_sizes: {table_sizes_result.get('error')}")
            metrics["table_sizes"] = table_sizes_result
        
        # Get database uptime
        metric_start = time.time()
        logger.info(f"Getting database uptime for {workspace_info['name']} analysis...")
        uptime_result = service.get_database_uptime()
        metric_time = time.time() - metric_start
        logger.info(f"Database uptime for {workspace_info['name']} completed in {metric_time:.2f}s")
        
        if uptime_result.get("success"):
            metrics["database_uptime"] = uptime_result
            successful_metrics.append("database_uptime")
        else:
            logger.warning(f"Database uptime for {workspace_info['name']} analysis failed: {uptime_result.get('error')}")
            failed_metrics.append(f"database_uptime: {uptime_result.get('error')}")
            metrics["database_uptime"] = uptime_result
        
        # Use Claude for analysis if we have any successful metrics
        if successful_metrics:
            logger.info(f"Analyzing {workspace_info['name']} performance with Claude AI using {len(successful_metrics)} successful metrics")
            
            try:
                # Get Claude service and analyze
                claude_service = get_claude_service()
                claude_result = claude_service.analyze_database_performance(question, metrics)
                
                if claude_result["success"]:
                    analysis_time = time.time() - start_time
                    logger.info(f"{workspace_info['name']} performance analysis completed successfully in {analysis_time:.2f}s")
                    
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
                        "workspace_info": workspace_info
                    })
                else:
                    logger.error(f"Claude analysis failed for {workspace_info['name']}: {claude_result['error']}")
                    return jsonify({
                        "success": False,
                        "error": f"Claude analysis failed for {workspace_info['name']}: {claude_result['error']}",
                        "system_stats": metrics.get("system_stats"),
                        "database_stats": metrics.get("database_stats"),
                        "performance_data": metrics.get("performance_metrics"),
                        "table_sizes": metrics.get("table_sizes"),
                        "database_uptime": metrics.get("database_uptime"),
                        "execution_time": time.time() - start_time,
                        "successful_metrics": successful_metrics,
                        "failed_metrics": failed_metrics,
                        "workspace_info": workspace_info
                    }), 500
                    
            except Exception as claude_error:
                logger.error(f"Claude service error for {workspace_info['name']} analysis: {str(claude_error)}")
                return jsonify({
                    "success": False,
                    "error": f"Claude AI service error for {workspace_info['name']}: {str(claude_error)}",
                    "system_stats": metrics.get("system_stats"),
                    "database_stats": metrics.get("database_stats"),
                    "performance_data": metrics.get("performance_metrics"),
                    "table_sizes": metrics.get("table_sizes"),
                    "database_uptime": metrics.get("database_uptime"),
                    "execution_time": time.time() - start_time,
                    "successful_metrics": successful_metrics,
                    "failed_metrics": failed_metrics,
                    "workspace_info": workspace_info
                }), 500
        else:
            return jsonify({
                "success": False,
                "error": f"All database metrics failed for {workspace_info['name']} analysis",
                "failed_metrics": failed_metrics,
                "execution_time": time.time() - start_time,
                "debug_data": metrics,
                "workspace_info": workspace_info
            }), 500
        
    except Exception as e:
        total_time = time.time() - start_time
        workspace_info = get_workspace_info()  # Get workspace info for error response
        workspace_name = workspace_info['name'] if workspace_info else 'Unknown workspace'
        
        logger.error(f"{workspace_name} analysis error after {total_time:.2f}s: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Analysis failed for {workspace_name}: {str(e)}",
            "error_type": type(e).__name__,
            "execution_time": total_time,
            "workspace_info": workspace_info
        }), 500

@reports_bp.route('/quick-metrics', methods=['POST'])
def quick_metrics():
    """Get quick database metrics from current workspace"""
    start_time = time.time()
    
    try:
        # Get current workspace service
        service = get_current_workspace_service()
        workspace_info = get_workspace_info()
        
        if not workspace_info:
            return jsonify({
                "success": False,
                "error": "No workspace selected. Please select a workspace first.",
                "workspace_required": True
            }), 400
        
        logger.info(f"Getting quick metrics for {workspace_info['name']} ({workspace_info['database_type']}) database")
        
        # Get essential metrics using workspace service
        metrics = {}
        successful_metrics = []
        failed_metrics = []
        
        # System stats
        metric_start = time.time()
        logger.info(f"Getting system stats for {workspace_info['name']} quick metrics...")
        system_result = service.get_system_stats()
        metric_time = time.time() - metric_start
        logger.info(f"System stats for {workspace_info['name']} completed in {metric_time:.2f}s")
        
        if system_result.get("success"):
            metrics["system_stats"] = system_result
            successful_metrics.append("system_stats")
        else:
            logger.warning(f"System stats for {workspace_info['name']} quick metrics failed: {system_result.get('error')}")
            failed_metrics.append(f"system_stats: {system_result.get('error')}")
            metrics["system_stats"] = system_result
        
        # Database stats
        metric_start = time.time()
        logger.info(f"Getting database stats for {workspace_info['name']} quick metrics...")
        db_stats_result = service.get_database_stats()
        metric_time = time.time() - metric_start
        logger.info(f"Database stats for {workspace_info['name']} completed in {metric_time:.2f}s")
        
        if db_stats_result.get("success"):
            metrics["database_stats"] = db_stats_result
            successful_metrics.append("database_stats")
        else:
            logger.warning(f"Database stats for {workspace_info['name']} quick metrics failed: {db_stats_result.get('error')}")
            failed_metrics.append(f"database_stats: {db_stats_result.get('error')}")
            metrics["database_stats"] = db_stats_result
        
        # Database uptime
        metric_start = time.time()
        logger.info(f"Getting database uptime for {workspace_info['name']} quick metrics...")
        uptime_result = service.get_database_uptime()
        metric_time = time.time() - metric_start
        logger.info(f"Database uptime for {workspace_info['name']} completed in {metric_time:.2f}s")
        
        if uptime_result.get("success"):
            metrics["database_uptime"] = uptime_result
            successful_metrics.append("database_uptime")
        else:
            logger.warning(f"Database uptime for {workspace_info['name']} quick metrics failed: {uptime_result.get('error')}")
            failed_metrics.append(f"database_uptime: {uptime_result.get('error')}")
            metrics["database_uptime"] = uptime_result
        
        # Add metadata
        metrics["timestamp"] = datetime.now().isoformat()
        metrics["metric_type"] = "quick_metrics"
        metrics["workspace_info"] = workspace_info
        
        total_time = time.time() - start_time
        logger.info(f"Quick metrics for {workspace_info['name']} completed in {total_time:.2f}s")
        logger.info(f"Successful quick metrics for {workspace_info['name']}: {successful_metrics}")
        if failed_metrics:
            logger.warning(f"Failed quick metrics for {workspace_info['name']}: {failed_metrics}")
        
        # Return success if at least some metrics worked
        if successful_metrics:
            return jsonify({
                "success": True,
                "data": metrics,
                "execution_time": total_time,
                "successful_metrics": successful_metrics,
                "failed_metrics": failed_metrics,
                "partial_success": len(failed_metrics) > 0,
                "message": f"Quick metrics completed for {workspace_info['name']} database with {len(successful_metrics)} successful metrics",
                "workspace_info": workspace_info
            })
        else:
            return jsonify({
                "success": False,
                "error": f"All quick metrics failed for {workspace_info['name']} database",
                "failed_metrics": failed_metrics,
                "execution_time": total_time,
                "debug_data": metrics,
                "workspace_info": workspace_info
            }), 500
        
    except Exception as e:
        total_time = time.time() - start_time
        workspace_info = get_workspace_info()  # Get workspace info for error response
        workspace_name = workspace_info['name'] if workspace_info else 'Unknown workspace'
        
        logger.error(f"Quick metrics error for {workspace_name} after {total_time:.2f}s: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Quick metrics failed for {workspace_name}: {str(e)}",
            "error_type": type(e).__name__,
            "execution_time": total_time,
            "workspace_info": workspace_info
        }), 500

@reports_bp.route('/table-analysis', methods=['POST'])
def table_analysis():
    """Get detailed table analysis from current workspace"""
    start_time = time.time()
    
    try:
        # Get current workspace service
        service = get_current_workspace_service()
        workspace_info = get_workspace_info()
        
        if not workspace_info:
            return jsonify({
                "success": False,
                "error": "No workspace selected. Please select a workspace first.",
                "workspace_required": True
            }), 400
        
        logger.info(f"Starting table analysis for {workspace_info['name']} ({workspace_info['database_type']}) database")
        
        # Get table information using workspace service
        metrics = {}
        successful_metrics = []
        failed_metrics = []
        
        # Get performance metrics (includes table stats)
        metric_start = time.time()
        logger.info(f"Getting performance metrics for {workspace_info['name']} table analysis...")
        performance_result = service.get_performance_metrics()
        metric_time = time.time() - metric_start
        logger.info(f"Performance metrics for {workspace_info['name']} completed in {metric_time:.2f}s")
        
        if performance_result.get("success"):
            metrics["performance_metrics"] = performance_result
            successful_metrics.append("performance_metrics")
        else:
            logger.warning(f"Performance metrics for {workspace_info['name']} table analysis failed: {performance_result.get('error')}")
            failed_metrics.append(f"performance_metrics: {performance_result.get('error')}")
            metrics["performance_metrics"] = performance_result
        
        # Get table sizes
        metric_start = time.time()
        logger.info(f"Getting table sizes for {workspace_info['name']}...")
        table_sizes_result = service.get_table_sizes()
        metric_time = time.time() - metric_start
        logger.info(f"Table sizes for {workspace_info['name']} completed in {metric_time:.2f}s")
        
        if table_sizes_result.get("success"):
            metrics["table_sizes"] = table_sizes_result
            successful_metrics.append("table_sizes")
        else:
            logger.warning(f"Table sizes for {workspace_info['name']} failed: {table_sizes_result.get('error')}")
            failed_metrics.append(f"table_sizes: {table_sizes_result.get('error')}")
            metrics["table_sizes"] = table_sizes_result
        
        # Get database stats for context
        metric_start = time.time()
        logger.info(f"Getting database stats for {workspace_info['name']} table analysis...")
        db_stats_result = service.get_database_stats()
        metric_time = time.time() - metric_start
        logger.info(f"Database stats for {workspace_info['name']} completed in {metric_time:.2f}s")
        
        if db_stats_result.get("success"):
            metrics["database_stats"] = db_stats_result
            successful_metrics.append("database_stats")
        else:
            logger.warning(f"Database stats for {workspace_info['name']} table analysis failed: {db_stats_result.get('error')}")
            failed_metrics.append(f"database_stats: {db_stats_result.get('error')}")
            metrics["database_stats"] = db_stats_result
        
        # Add metadata
        metrics["timestamp"] = datetime.now().isoformat()
        metrics["analysis_type"] = "table_analysis"
        metrics["workspace_info"] = workspace_info
        
        total_time = time.time() - start_time
        logger.info(f"Table analysis for {workspace_info['name']} completed in {total_time:.2f}s")
        logger.info(f"Successful table metrics for {workspace_info['name']}: {successful_metrics}")
        if failed_metrics:
            logger.warning(f"Failed table metrics for {workspace_info['name']}: {failed_metrics}")
        
        # Return success if at least some metrics worked
        if successful_metrics:
            return jsonify({
                "success": True,
                "data": metrics,
                "execution_time": total_time,
                "successful_metrics": successful_metrics,
                "failed_metrics": failed_metrics,
                "partial_success": len(failed_metrics) > 0,
                "message": f"Table analysis completed for {workspace_info['name']} database with {len(successful_metrics)} successful metrics",
                "workspace_info": workspace_info
            })
        else:
            return jsonify({
                "success": False,
                "error": f"All table analysis metrics failed for {workspace_info['name']} database",
                "failed_metrics": failed_metrics,
                "execution_time": total_time,
                "debug_data": metrics,
                "workspace_info": workspace_info
            }), 500
        
    except Exception as e:
        total_time = time.time() - start_time
        workspace_info = get_workspace_info()  # Get workspace info for error response
        workspace_name = workspace_info['name'] if workspace_info else 'Unknown workspace'
        
        logger.error(f"Table analysis error for {workspace_name} after {total_time:.2f}s: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Table analysis failed for {workspace_name}: {str(e)}",
            "error_type": type(e).__name__,
            "execution_time": total_time,
            "workspace_info": workspace_info
        }), 500

@reports_bp.route('/debug-table-analysis', methods=['GET'])
def debug_table_analysis():
    """Debug endpoint to test table analysis functionality for current workspace"""
    try:
        # Get current workspace service
        service = get_current_workspace_service()
        workspace_info = get_workspace_info()
        
        if not workspace_info:
            return jsonify({
                "success": False,
                "error": "No workspace selected. Please select a workspace first.",
                "workspace_required": True
            })
        
        logger.info(f"Debug table analysis endpoint called for {workspace_info['name']}")
        
        # Test connection
        try:
            connection_result = service.test_connection()
            connection_status = "SUCCESS" if connection_result.get("success") else f"FAILED: {connection_result.get('error')}"
        except Exception as e:
            connection_status = f"FAILED: {str(e)}"
        
        # Test simple query (for PostgreSQL workspaces)
        simple_status = "N/A"
        simple_result = None
        if workspace_info['database_type'] == 'postgresql':
            try:
                simple_result = service.execute_query("SELECT current_database() as db_name, current_user")
                simple_status = "SUCCESS" if simple_result.get("success") else f"FAILED: {simple_result.get('error')}"
            except Exception as e:
                simple_status = f"FAILED: {str(e)}"
        elif workspace_info['database_type'] == 'oracle':
            simple_status = "MOCK - Oracle service implemented"
        
        # Test table sizes query
        try:
            table_result = service.get_table_sizes()
            table_status = "SUCCESS" if table_result.get("success") else f"FAILED: {table_result.get('error')}"
        except Exception as e:
            table_status = f"FAILED: {str(e)}"
        
        # Get connection info
        try:
            conn_info = service.get_connection_info()
            conn_info_status = "SUCCESS"
        except Exception as e:
            conn_info = {"error": str(e)}
            conn_info_status = f"FAILED: {str(e)}"
        
        return jsonify({
            "success": True,
            "debug_info": {
                "workspace_name": workspace_info['name'],
                "workspace_id": workspace_info['id'],
                "database_type": workspace_info['database_type'],
                "description": workspace_info['description'],
                "service_class": service.__class__.__name__,
                "connection_check": connection_status,
                "simple_query_check": simple_status,
                "table_sizes_check": table_status,
                "connection_info_check": conn_info_status,
                "connection_info": conn_info,
                "simple_query_result": simple_result,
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
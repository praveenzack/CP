import logging
from flask import Blueprint, render_template, request, jsonify, current_app
from app.services.claude_service import get_claude_service

logger = logging.getLogger(__name__)

settings_bp = Blueprint('settings', __name__, url_prefix='/settings')

@settings_bp.route('/')
def index():
    """Settings page"""
    return render_template('settings.html')

@settings_bp.route('/test-claude', methods=['POST'])
def test_claude():
    """Test Claude API connection"""
    try:
        logger.info("Testing Claude API connection...")
        
        # Get Claude service
        claude_service = get_claude_service()
        
        # Test the connection
        result = claude_service.test_connection()
        
        if result["success"]:
            logger.info("Claude API test successful")
            return jsonify({
                "success": True,
                "message": "Claude API is working correctly",
                "response": result["response"],
                "model": result["model"],
                "usage": result["usage"]
            })
        else:
            logger.error(f"Claude API test failed: {result['error']}")
            return jsonify({
                "success": False,
                "error": result["error"],
                "error_type": result.get("error_type", "Unknown")
            }), 500
            
    except Exception as e:
        logger.error(f"Claude test endpoint error: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Claude test failed: {str(e)}",
            "error_type": type(e).__name__
        }), 500

@settings_bp.route('/test-db', methods=['POST'])
def test_db():
    """Test database connection"""
    try:
        from app.services.mcp_client import MCPClient
        
        db_config = {
            'DB_HOST': current_app.config.get('DB_HOST'),
            'DB_PORT': current_app.config.get('DB_PORT'),
            'DB_NAME': current_app.config.get('DB_NAME'),
            'DB_USER': current_app.config.get('DB_USER'),
            'DB_PASSWORD': current_app.config.get('DB_PASSWORD')
        }
        
        missing_configs = [k for k, v in db_config.items() if not v]
        if missing_configs:
            return jsonify({
                "success": False,
                "error": f"Missing database configuration: {missing_configs}"
            }), 500
        
        client = MCPClient(db_config)
        result = client.execute_query("SELECT current_database(), current_user, version()")
        
        if result.get("success"):
            return jsonify({
                "success": True,
                "message": "Database connection successful",
                "data": result["data"]
            })
        else:
            return jsonify({
                "success": False,
                "error": result.get("error", "Unknown database error")
            }), 500
            
    except Exception as e:
        logger.error(f"Database test error: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Database test failed: {str(e)}"
        }), 500
    
@settings_bp.route('/debug-claude', methods=['GET', 'POST'])
def debug_claude():
    """Debug Claude API endpoint - accepts both GET and POST"""
    try:
        logger.info("Debug Claude endpoint called")
        
        # Simple test response
        return jsonify({
            "success": True,
            "message": "Claude debug endpoint is working",
            "method": request.method,
            "timestamp": "2025-06-10T19:49:25.000Z",
            "debug": True
        })
        
    except Exception as e:
        logger.error(f"Debug Claude error: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e),
            "debug": True
        }), 500
"""
Workspace management routes for ContextPulse.

Provides REST API endpoints for workspace CRUD operations:
- GET /api/workspaces - List all workspaces
- POST /api/workspaces - Create new workspace
- GET /api/workspaces/<id> - Get workspace by ID
- PUT /api/workspaces/<id> - Update workspace
- DELETE /api/workspaces/<id> - Delete workspace
- POST /api/workspaces/<id>/test - Test workspace connection
"""

from flask import Blueprint, request, jsonify, session
from app.models.workspace import (
    workspace_manager,
    WorkspaceConfig,
    DatabaseType,
    create_postgresql_workspace,
    create_oracle_workspace
)
from app.services.session_manager import SessionManager
import logging

# Create blueprint for workspace API routes
workspaces_bp = Blueprint('workspaces', __name__)

# Set up logging
logger = logging.getLogger(__name__)


@workspaces_bp.route('/api/workspaces', methods=['GET'])
def list_workspaces():
    """List all active workspaces."""
    try:
        active_only = request.args.get('active', 'true').lower() == 'true'
        workspaces = workspace_manager.list_workspaces(active_only=active_only)
        
        # Add current workspace indicator
        current_workspace_id = SessionManager.get_workspace_id()
        for workspace in workspaces:
            workspace['is_current'] = workspace['id'] == current_workspace_id
        
        return jsonify({
            'success': True,
            'data': workspaces,
            'count': len(workspaces)
        })
        
    except Exception as e:
        logger.error(f"Error listing workspaces: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@workspaces_bp.route('/api/workspaces/<int:workspace_id>', methods=['GET'])
def get_workspace(workspace_id):
    """Get workspace by ID."""
    try:
        workspace = workspace_manager.get_workspace(workspace_id)
        
        if not workspace:
            return jsonify({
                'success': False,
                'error': 'Workspace not found'
            }), 404
        
        workspace_dict = workspace.to_dict()
        workspace_dict['id'] = workspace_id
        
        return jsonify({
            'success': True,
            'data': workspace_dict
        })
        
    except Exception as e:
        logger.error(f"Error getting workspace {workspace_id}: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@workspaces_bp.route('/api/workspaces', methods=['POST'])
def create_workspace():
    """Create a new workspace."""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No JSON data provided'
            }), 400
        
        # Validate required fields
        required_fields = ['name', 'database_type', 'connection_config']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return jsonify({
                'success': False,
                'error': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        # Validate database type
        try:
            db_type = DatabaseType(data['database_type'])
        except ValueError:
            return jsonify({
                'success': False,
                'error': f'Invalid database type. Must be one of: {[t.value for t in DatabaseType]}'
            }), 400
        
        # Create workspace configuration
        workspace_config = WorkspaceConfig(
            name=data['name'],
            database_type=db_type,
            connection_config=data['connection_config'],
            description=data.get('description'),
            is_active=data.get('is_active', True)
        )
        
        # Check for duplicate name
        existing = workspace_manager.get_workspace_by_name(workspace_config.name)
        if existing:
            return jsonify({
                'success': False,
                'error': f'Workspace with name "{workspace_config.name}" already exists'
            }), 400
        
        # Create workspace
        workspace_id = workspace_manager.create_workspace(workspace_config)
        
        # Get the created workspace with ID
        created_workspace = workspace_manager.get_workspace(workspace_id)
        workspace_dict = created_workspace.to_dict()
        workspace_dict['id'] = workspace_id
        
        logger.info(f"Created workspace: {workspace_config.name} (ID: {workspace_id})")
        
        return jsonify({
            'success': True,
            'data': workspace_dict,
            'message': 'Workspace created successfully'
        }), 201
        
    except Exception as e:
        logger.error(f"Error creating workspace: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@workspaces_bp.route('/api/workspaces/<int:workspace_id>', methods=['PUT'])
def update_workspace(workspace_id):
    """Update workspace configuration."""
    try:
        # Check if workspace exists
        existing_workspace = workspace_manager.get_workspace(workspace_id)
        if not existing_workspace:
            return jsonify({
                'success': False,
                'error': 'Workspace not found'
            }), 404
        
        data = request.get_json()
        if not data:
            return jsonify({
                'success': False,
                'error': 'No JSON data provided'
            }), 400
        
        # Validate database type if provided
        if 'database_type' in data:
            try:
                DatabaseType(data['database_type'])
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': f'Invalid database type. Must be one of: {[t.value for t in DatabaseType]}'
                }), 400
        
        # Check for name conflicts if name is being updated
        if 'name' in data and data['name'] != existing_workspace.name:
            existing_name = workspace_manager.get_workspace_by_name(data['name'])
            if existing_name:
                return jsonify({
                    'success': False,
                    'error': f'Workspace with name "{data["name"]}" already exists'
                }), 400
        
        # Update workspace
        success = workspace_manager.update_workspace(workspace_id, data)
        
        if not success:
            return jsonify({
                'success': False,
                'error': 'Failed to update workspace'
            }), 500
        
        # Get updated workspace
        updated_workspace = workspace_manager.get_workspace(workspace_id)
        workspace_dict = updated_workspace.to_dict()
        workspace_dict['id'] = workspace_id
        
        logger.info(f"Updated workspace: {workspace_id}")
        
        return jsonify({
            'success': True,
            'data': workspace_dict,
            'message': 'Workspace updated successfully'
        })
        
    except Exception as e:
        logger.error(f"Error updating workspace {workspace_id}: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@workspaces_bp.route('/api/workspaces/<int:workspace_id>', methods=['DELETE'])
def delete_workspace(workspace_id):
    """Delete workspace (soft delete by default)."""
    try:
        # Check if workspace exists
        workspace = workspace_manager.get_workspace(workspace_id)
        if not workspace:
            return jsonify({
                'success': False,
                'error': 'Workspace not found'
            }), 404
        
        # Check if this is the current workspace
        current_workspace_id = SessionManager.get_workspace_id()
        if current_workspace_id == workspace_id:
            # Clear current workspace from session
            SessionManager.clear_workspace()
            logger.info(f"Cleared current workspace from session: {workspace_id}")
        
        # Determine if hard delete is requested
        hard_delete = request.args.get('hard', 'false').lower() == 'true'
        
        success = workspace_manager.delete_workspace(workspace_id, soft_delete=not hard_delete)
        
        if not success:
            return jsonify({
                'success': False,
                'error': 'Failed to delete workspace'
            }), 500
        
        delete_type = 'permanently deleted' if hard_delete else 'deactivated'
        logger.info(f"Workspace {workspace_id} {delete_type}")
        
        return jsonify({
            'success': True,
            'message': f'Workspace {delete_type} successfully'
        })
        
    except Exception as e:
        logger.error(f"Error deleting workspace {workspace_id}: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@workspaces_bp.route('/api/workspaces/<int:workspace_id>/test', methods=['POST'])
def test_workspace_connection(workspace_id):
    """Test workspace database connection."""
    try:
        workspace = workspace_manager.get_workspace(workspace_id)
        if not workspace:
            return jsonify({
                'success': False,
                'error': 'Workspace not found'
            }), 404
        
        # Test connection
        result = workspace_manager.test_connection(workspace)
        
        logger.info(f"Connection test for workspace {workspace_id}: {'success' if result['success'] else 'failed'}")
        
        return jsonify({
            'success': True,
            'data': result
        })
        
    except Exception as e:
        logger.error(f"Error testing workspace {workspace_id} connection: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@workspaces_bp.route('/api/workspaces/<int:workspace_id>/select', methods=['POST'])
def select_workspace(workspace_id):
    """Set workspace as current/active workspace."""
    try:
        workspace = workspace_manager.get_workspace(workspace_id)
        if not workspace:
            return jsonify({
                'success': False,
                'error': 'Workspace not found'
            }), 404
        
        if not workspace.is_active:
            return jsonify({
                'success': False,
                'error': 'Cannot select inactive workspace'
            }), 400
        
        # Set as current workspace in session
        if not SessionManager.set_workspace(workspace_id, workspace):
            return jsonify({
                'success': False,
                'error': 'Failed to set workspace in session'
            }), 500
        
        logger.info(f"Selected workspace: {workspace.name} (ID: {workspace_id})")
        
        return jsonify({
            'success': True,
            'message': f'Selected workspace: {workspace.name}',
            'data': {
                'id': workspace_id,
                'name': workspace.name,
                'database_type': workspace.database_type.value
            }
        })
        
    except Exception as e:
        logger.error(f"Error selecting workspace {workspace_id}: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@workspaces_bp.route('/api/workspaces/current', methods=['GET'])
def get_current_workspace():
    """Get the currently selected workspace."""
    try:
        workspace_info = SessionManager.get_workspace_info()
        
        if not workspace_info:
            return jsonify({
                'success': True,
                'data': None,
                'message': 'No workspace currently selected'
            })
        
        # Validate workspace still exists (SessionManager handles this automatically)
        if not SessionManager.validate_workspace():
            return jsonify({
                'success': True,
                'data': None,
                'message': 'Previous workspace no longer available'
            })
            
            return jsonify({
                'success': True,
                'data': None,
                'message': 'Current workspace no longer exists'
            })
        
        # Get fresh workspace info from session
        workspace_info = SessionManager.get_workspace_info()
        
        return jsonify({
            'success': True,
            'data': workspace_info
        })
        
    except Exception as e:
        logger.error(f"Error getting current workspace: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@workspaces_bp.route('/api/workspaces/current', methods=['DELETE'])
def clear_current_workspace():
    """Clear the currently selected workspace."""
    try:
        current_workspace_name = session.get('current_workspace_name', 'Unknown')
        
        # Clear workspace from session
        session.pop('current_workspace_id', None)
        session.pop('current_workspace_name', None)
        session.pop('current_workspace_type', None)
        
        logger.info(f"Cleared current workspace from session: {current_workspace_name}")
        
        return jsonify({
            'success': True,
            'message': 'Workspace selection cleared successfully'
        })
        
    except Exception as e:
        logger.error(f"Error clearing current workspace: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@workspaces_bp.route('/api/workspaces/templates', methods=['GET'])
def get_workspace_templates():
    """Get workspace configuration templates."""
    try:
        templates = {
            'postgresql': {
                'name': 'PostgreSQL Workspace',
                'database_type': 'postgresql',
                'connection_config': {
                    'host': 'localhost',
                    'port': 5432,
                    'database': 'postgres',
                    'username': 'postgres',
                    'password': ''
                },
                'description': 'PostgreSQL database workspace'
            },
            'oracle': {
                'name': 'Oracle Workspace',
                'database_type': 'oracle',
                'connection_config': {
                    'host': 'localhost',
                    'port': 1521,
                    'service_name': 'XEPDB1',
                    'username': 'system',
                    'password': ''
                },
                'description': 'Oracle database workspace'
            }
        }
        
        return jsonify({
            'success': True,
            'data': templates
        })
        
    except Exception as e:
        logger.error(f"Error getting workspace templates: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@workspaces_bp.route('/api/session/workspace', methods=['GET'])
def get_session_workspace():
    """Get current workspace from session."""
    try:
        workspace_info = SessionManager.get_workspace_info()
        
        return jsonify({
            'success': True,
            'workspace_id': workspace_info['id'] if workspace_info else None,
            'workspace_name': workspace_info['name'] if workspace_info else None,
            'workspace_type': workspace_info['database_type'] if workspace_info else None,
            'has_workspace': workspace_info is not None,
            'data': workspace_info
        })
        
    except Exception as e:
        logger.error(f"Error getting session workspace: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@workspaces_bp.route('/api/session/info', methods=['GET'])
def get_session_info():
    """Get comprehensive session information."""
    try:
        session_info = SessionManager.get_session_info()
        
        return jsonify({
            'success': True,
            'data': session_info
        })
        
    except Exception as e:
        logger.error(f"Error getting session info: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@workspaces_bp.route('/api/session/clear', methods=['POST'])
def clear_session():
    """Clear the current session."""
    try:
        success = SessionManager.clear_session()
        
        return jsonify({
            'success': success,
            'message': 'Session cleared successfully' if success else 'Failed to clear session'
        })
        
    except Exception as e:
        logger.error(f"Error clearing session: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@workspaces_bp.route('/api/session/preferences', methods=['GET', 'POST'])
def manage_user_preferences():
    """Get or update user preferences."""
    try:
        if request.method == 'GET':
            preferences = SessionManager.get_user_preferences()
            return jsonify({
                'success': True,
                'data': preferences
            })
        
        elif request.method == 'POST':
            data = request.get_json()
            
            if not data:
                return jsonify({
                    'success': False,
                    'error': 'No preference data provided'
                }), 400
            
            # Update preferences
            success_count = 0
            errors = []
            
            for key, value in data.items():
                if SessionManager.set_user_preference(key, value):
                    success_count += 1
                else:
                    errors.append(f"Failed to set {key}")
            
            return jsonify({
                'success': len(errors) == 0,
                'updated': success_count,
                'errors': errors,
                'data': SessionManager.get_user_preferences()
            })
            
    except Exception as e:
        logger.error(f"Error managing user preferences: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Error handlers for the blueprint
@workspaces_bp.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404


@workspaces_bp.errorhandler(405)
def method_not_allowed(error):
    return jsonify({
        'success': False,
        'error': 'Method not allowed'
    }), 405
"""
Session Management Service for ContextPulse.

Provides centralized session management for workspace state persistence
across page navigation and user interactions.
"""

import logging
from datetime import datetime, timedelta
from flask import session, request, g
from typing import Dict, Any, Optional, Union
from app.models.workspace import workspace_manager, WorkspaceConfig

logger = logging.getLogger(__name__)


class SessionManager:
    """Centralized session management for workspace context."""
    
    # Session keys
    WORKSPACE_ID_KEY = 'current_workspace_id'
    WORKSPACE_NAME_KEY = 'current_workspace_name'
    WORKSPACE_TYPE_KEY = 'current_workspace_type'
    WORKSPACE_DESCRIPTION_KEY = 'current_workspace_description'
    WORKSPACE_SELECTED_AT_KEY = 'workspace_selected_at'
    USER_PREFERENCES_KEY = 'user_preferences'
    SESSION_START_KEY = 'session_start'
    LAST_ACTIVITY_KEY = 'last_activity'
    
    @classmethod
    def initialize_session(cls):
        """Initialize a new session with default values."""
        if cls.SESSION_START_KEY not in session:
            session[cls.SESSION_START_KEY] = datetime.now().isoformat()
            logger.info("New session initialized")
        
        cls.update_last_activity()
    
    @classmethod
    def update_last_activity(cls):
        """Update the last activity timestamp."""
        session[cls.LAST_ACTIVITY_KEY] = datetime.now().isoformat()
    
    @classmethod
    def get_session_info(cls) -> Dict[str, Any]:
        """Get comprehensive session information."""
        return {
            'session_id': session.get('_id'),
            'session_start': session.get(cls.SESSION_START_KEY),
            'last_activity': session.get(cls.LAST_ACTIVITY_KEY),
            'has_workspace': cls.has_workspace(),
            'workspace_info': cls.get_workspace_info(),
            'user_preferences': cls.get_user_preferences(),
            'is_permanent': session.permanent,
            'session_data_size': len(str(dict(session)))
        }
    
    @classmethod
    def set_workspace(cls, workspace_id: int, workspace_config: WorkspaceConfig = None) -> bool:
        """
        Set the current workspace in session.
        
        Args:
            workspace_id: ID of the workspace to set as current
            workspace_config: Optional workspace config (will be fetched if not provided)
        
        Returns:
            bool: True if workspace was successfully set, False otherwise
        """
        try:
            # Get workspace config if not provided
            if workspace_config is None:
                workspace_config = workspace_manager.get_workspace(workspace_id)
            
            if not workspace_config:
                logger.error(f"Cannot set workspace {workspace_id}: workspace not found")
                return False
            
            if not workspace_config.is_active:
                logger.error(f"Cannot set workspace {workspace_id}: workspace is inactive")
                return False
            
            # Set workspace information in session
            session[cls.WORKSPACE_ID_KEY] = workspace_id
            session[cls.WORKSPACE_NAME_KEY] = workspace_config.name
            session[cls.WORKSPACE_TYPE_KEY] = workspace_config.database_type.value
            session[cls.WORKSPACE_DESCRIPTION_KEY] = workspace_config.description
            session[cls.WORKSPACE_SELECTED_AT_KEY] = datetime.now().isoformat()
            
            cls.update_last_activity()
            
            logger.info(f"Workspace set in session: {workspace_config.name} (ID: {workspace_id})")
            return True
            
        except Exception as e:
            logger.error(f"Error setting workspace {workspace_id} in session: {e}")
            return False
    
    @classmethod
    def get_workspace_id(cls) -> Optional[int]:
        """Get the current workspace ID from session."""
        return session.get(cls.WORKSPACE_ID_KEY)
    
    @classmethod
    def get_workspace_name(cls) -> Optional[str]:
        """Get the current workspace name from session."""
        return session.get(cls.WORKSPACE_NAME_KEY)
    
    @classmethod
    def get_workspace_type(cls) -> Optional[str]:
        """Get the current workspace database type from session."""
        return session.get(cls.WORKSPACE_TYPE_KEY)
    
    @classmethod
    def get_workspace_description(cls) -> Optional[str]:
        """Get the current workspace description from session."""
        return session.get(cls.WORKSPACE_DESCRIPTION_KEY)
    
    @classmethod
    def get_workspace_selected_at(cls) -> Optional[str]:
        """Get the timestamp when workspace was selected."""
        return session.get(cls.WORKSPACE_SELECTED_AT_KEY)
    
    @classmethod
    def has_workspace(cls) -> bool:
        """Check if a workspace is currently selected in session."""
        return cls.get_workspace_id() is not None
    
    @classmethod
    def get_workspace_info(cls) -> Optional[Dict[str, Any]]:
        """Get comprehensive workspace information from session."""
        workspace_id = cls.get_workspace_id()
        
        if not workspace_id:
            return None
        
        return {
            'id': workspace_id,
            'name': cls.get_workspace_name(),
            'database_type': cls.get_workspace_type(),
            'description': cls.get_workspace_description(),
            'selected_at': cls.get_workspace_selected_at()
        }
    
    @classmethod
    def clear_workspace(cls) -> bool:
        """Clear the current workspace from session."""
        try:
            workspace_name = cls.get_workspace_name()
            
            # Remove workspace-related session data
            session.pop(cls.WORKSPACE_ID_KEY, None)
            session.pop(cls.WORKSPACE_NAME_KEY, None)
            session.pop(cls.WORKSPACE_TYPE_KEY, None)
            session.pop(cls.WORKSPACE_DESCRIPTION_KEY, None)
            session.pop(cls.WORKSPACE_SELECTED_AT_KEY, None)
            
            cls.update_last_activity()
            
            logger.info(f"Workspace cleared from session: {workspace_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error clearing workspace from session: {e}")
            return False
    
    @classmethod
    def validate_workspace(cls) -> bool:
        """
        Validate that the current workspace in session still exists and is active.
        Clears session if workspace is invalid.
        
        Returns:
            bool: True if workspace is valid, False if invalid or cleared
        """
        workspace_id = cls.get_workspace_id()
        
        if not workspace_id:
            return False
        
        try:
            workspace_config = workspace_manager.get_workspace(workspace_id)
            
            if not workspace_config:
                logger.warning(f"Session workspace {workspace_id} no longer exists, clearing session")
                cls.clear_workspace()
                return False
            
            if not workspace_config.is_active:
                logger.warning(f"Session workspace {workspace_id} is inactive, clearing session")
                cls.clear_workspace()
                return False
            
            # Check if workspace data in session is up to date
            session_name = cls.get_workspace_name()
            session_type = cls.get_workspace_type()
            
            if (session_name != workspace_config.name or 
                session_type != workspace_config.database_type.value):
                logger.info(f"Session workspace data outdated, updating")
                cls.set_workspace(workspace_id, workspace_config)
            
            return True
            
        except Exception as e:
            logger.error(f"Error validating session workspace: {e}")
            cls.clear_workspace()
            return False
    
    @classmethod
    def get_user_preferences(cls) -> Dict[str, Any]:
        """Get user preferences from session."""
        return session.get(cls.USER_PREFERENCES_KEY, {
            'theme': 'auto',
            'auto_refresh': True,
            'refresh_interval': 60,
            'default_chart_type': 'line',
            'notifications_enabled': True
        })
    
    @classmethod
    def set_user_preference(cls, key: str, value: Any) -> bool:
        """Set a user preference in session."""
        try:
            preferences = cls.get_user_preferences()
            preferences[key] = value
            session[cls.USER_PREFERENCES_KEY] = preferences
            cls.update_last_activity()
            
            logger.debug(f"User preference set: {key} = {value}")
            return True
            
        except Exception as e:
            logger.error(f"Error setting user preference {key}: {e}")
            return False
    
    @classmethod
    def get_user_preference(cls, key: str, default: Any = None) -> Any:
        """Get a specific user preference."""
        preferences = cls.get_user_preferences()
        return preferences.get(key, default)
    
    @classmethod
    def clear_session(cls) -> bool:
        """Clear all session data."""
        try:
            session.clear()
            logger.info("Session cleared completely")
            return True
            
        except Exception as e:
            logger.error(f"Error clearing session: {e}")
            return False
    
    @classmethod
    def get_session_duration(cls) -> Optional[timedelta]:
        """Get the duration of the current session."""
        start_time_str = session.get(cls.SESSION_START_KEY)
        
        if not start_time_str:
            return None
        
        try:
            start_time = datetime.fromisoformat(start_time_str)
            return datetime.now() - start_time
        except Exception:
            return None
    
    @classmethod
    def is_session_expired(cls, max_age_hours: int = 24) -> bool:
        """Check if the session has exceeded the maximum age."""
        duration = cls.get_session_duration()
        
        if not duration:
            return False
        
        return duration > timedelta(hours=max_age_hours)
    
    @classmethod
    def refresh_workspace_data(cls) -> bool:
        """Refresh workspace data in session from database."""
        workspace_id = cls.get_workspace_id()
        
        if not workspace_id:
            return False
        
        try:
            workspace_config = workspace_manager.get_workspace(workspace_id)
            
            if workspace_config and workspace_config.is_active:
                cls.set_workspace(workspace_id, workspace_config)
                logger.info(f"Workspace data refreshed for workspace {workspace_id}")
                return True
            else:
                logger.warning(f"Cannot refresh workspace data: workspace {workspace_id} invalid")
                cls.clear_workspace()
                return False
                
        except Exception as e:
            logger.error(f"Error refreshing workspace data: {e}")
            return False


class SessionMiddleware:
    """Middleware for automatic session management."""
    
    @staticmethod
    def before_request():
        """
        Executed before each request to ensure session is valid.
        This should be registered as a Flask before_request handler.
        """
        # Initialize session if needed
        SessionManager.initialize_session()
        
        # Validate workspace if present
        if SessionManager.has_workspace():
            SessionManager.validate_workspace()
        
        # Store session info in Flask g for template access
        g.session_info = SessionManager.get_session_info()
        g.workspace_info = SessionManager.get_workspace_info()
        g.user_preferences = SessionManager.get_user_preferences()
    
    @staticmethod
    def after_request(response):
        """
        Executed after each request for cleanup.
        This should be registered as a Flask after_request handler.
        """
        # Update last activity on successful requests
        if response.status_code < 400:
            SessionManager.update_last_activity()
        
        return response


# Convenience functions for template and route usage
def get_current_workspace_info() -> Optional[Dict[str, Any]]:
    """Get current workspace info (for use in templates and routes)."""
    return SessionManager.get_workspace_info()


def get_current_workspace_id() -> Optional[int]:
    """Get current workspace ID (for use in templates and routes)."""
    return SessionManager.get_workspace_id()


def has_current_workspace() -> bool:
    """Check if workspace is selected (for use in templates and routes)."""
    return SessionManager.has_workspace()


def require_workspace():
    """Decorator to require workspace selection for routes."""
    from functools import wraps
    from flask import jsonify, redirect, url_for, request
    
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not SessionManager.has_workspace():
                # For API endpoints, return JSON error
                if request.is_json or request.path.startswith('/api/'):
                    return jsonify({
                        'success': False,
                        'error': 'No workspace selected. Please select a workspace first.',
                        'workspace_required': True
                    }), 400
                
                # For regular pages, redirect to home with workspace selection
                return redirect(url_for('main.index', workspace_required=1))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator
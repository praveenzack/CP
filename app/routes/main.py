from flask import Blueprint, render_template, request
from app.services.session_manager import SessionManager

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    # Check if workspace selection was requested
    workspace_required = request.args.get('workspace_required', False)
    
    return render_template('index.html', workspace_required=workspace_required)
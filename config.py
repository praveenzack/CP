import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY')
    MCP_SERVER_URL = os.environ.get('MCP_SERVER_URL') or 'postgresql://localhost:5432'
    
    # PostgreSQL connection details for MCP
    DB_HOST = os.environ.get('DB_HOST') or 'localhost'
    DB_PORT = os.environ.get('DB_PORT') or '5432'
    DB_NAME = os.environ.get('DB_NAME') or 'postgres'
    DB_USER = os.environ.get('DB_USER') or 'postgres'
    DB_PASSWORD = os.environ.get('DB_PASSWORD') or 'password'
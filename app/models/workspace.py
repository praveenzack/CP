"""
Workspace data model for ContextPulse.

Handles workspace configuration for multi-database analytics support.
Supports both PostgreSQL and Oracle database connections.
"""

import os
import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional, Union
from dataclasses import dataclass, asdict
from enum import Enum


class DatabaseType(Enum):
    """Supported database types."""
    POSTGRESQL = "postgresql"
    ORACLE = "oracle"


@dataclass
class WorkspaceConfig:
    """Workspace configuration data class."""
    name: str
    database_type: DatabaseType
    connection_config: Dict[str, Union[str, int]]
    description: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    is_active: bool = True
    
    def __post_init__(self):
        """Set timestamps if not provided."""
        now = datetime.utcnow().isoformat()
        if self.created_at is None:
            self.created_at = now
        if self.updated_at is None:
            self.updated_at = now
    
    def to_dict(self) -> Dict:
        """Convert workspace config to dictionary."""
        data = asdict(self)
        data['database_type'] = self.database_type.value
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'WorkspaceConfig':
        """Create workspace config from dictionary."""
        data = data.copy()
        data['database_type'] = DatabaseType(data['database_type'])
        return cls(**data)
    
    def get_connection_string(self) -> str:
        """Generate connection string based on database type."""
        config = self.connection_config
        
        if self.database_type == DatabaseType.POSTGRESQL:
            host = config.get('host', 'localhost')
            port = config.get('port', 5432)
            database = config.get('database', 'postgres')
            username = config.get('username', 'postgres')
            password = config.get('password', '')
            
            return f"host={host} port={port} dbname={database} user={username} password={password}"
            
        elif self.database_type == DatabaseType.ORACLE:
            host = config.get('host', 'localhost')
            port = config.get('port', 1521)
            service_name = config.get('service_name', 'XEPDB1')
            username = config.get('username', 'system')
            password = config.get('password', '')
            
            return f"{username}/{password}@{host}:{port}/{service_name}"
        
        else:
            raise ValueError(f"Unsupported database type: {self.database_type}")


class WorkspaceManager:
    """Manages workspace configurations with SQLite persistence."""
    
    def __init__(self, db_path: Optional[str] = None):
        """Initialize workspace manager."""
        if db_path is None:
            # Default to data directory in app root
            app_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            data_dir = os.path.join(app_root, 'data')
            os.makedirs(data_dir, exist_ok=True)
            db_path = os.path.join(data_dir, 'workspaces.db')
        
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """Initialize the SQLite database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS workspaces (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    database_type TEXT NOT NULL,
                    connection_config TEXT NOT NULL,
                    description TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    is_active INTEGER DEFAULT 1
                )
            ''')
            conn.commit()
    
    def create_workspace(self, workspace: WorkspaceConfig) -> int:
        """Create a new workspace configuration."""
        workspace.updated_at = datetime.utcnow().isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute('''
                INSERT INTO workspaces 
                (name, database_type, connection_config, description, created_at, updated_at, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                workspace.name,
                workspace.database_type.value,
                json.dumps(workspace.connection_config),
                workspace.description,
                workspace.created_at,
                workspace.updated_at,
                int(workspace.is_active)
            ))
            conn.commit()
            return cursor.lastrowid
    
    def get_workspace(self, workspace_id: int) -> Optional[WorkspaceConfig]:
        """Get workspace by ID."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                'SELECT * FROM workspaces WHERE id = ?', (workspace_id,)
            )
            row = cursor.fetchone()
            
            if row:
                return self._row_to_workspace(row)
            return None
    
    def get_workspace_by_name(self, name: str) -> Optional[WorkspaceConfig]:
        """Get workspace by name."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                'SELECT * FROM workspaces WHERE name = ?', (name,)
            )
            row = cursor.fetchone()
            
            if row:
                return self._row_to_workspace(row)
            return None
    
    def list_workspaces(self, active_only: bool = True) -> List[Dict]:
        """List all workspaces."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            
            query = 'SELECT * FROM workspaces'
            params = ()
            
            if active_only:
                query += ' WHERE is_active = 1'
            
            query += ' ORDER BY name ASC'
            
            cursor = conn.execute(query, params)
            rows = cursor.fetchall()
            
            return [self._row_to_dict(row) for row in rows]
    
    def update_workspace(self, workspace_id: int, updates: Dict) -> bool:
        """Update workspace configuration."""
        updates['updated_at'] = datetime.utcnow().isoformat()
        
        # Convert database_type to string if it's an enum
        if 'database_type' in updates and isinstance(updates['database_type'], DatabaseType):
            updates['database_type'] = updates['database_type'].value
        
        # Convert connection_config to JSON string if it's a dict
        if 'connection_config' in updates and isinstance(updates['connection_config'], dict):
            updates['connection_config'] = json.dumps(updates['connection_config'])
        
        # Convert is_active to int if it's a boolean
        if 'is_active' in updates and isinstance(updates['is_active'], bool):
            updates['is_active'] = int(updates['is_active'])
        
        set_clause = ', '.join(f'{key} = ?' for key in updates.keys())
        values = list(updates.values()) + [workspace_id]
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                f'UPDATE workspaces SET {set_clause} WHERE id = ?',
                values
            )
            conn.commit()
            return cursor.rowcount > 0
    
    def delete_workspace(self, workspace_id: int, soft_delete: bool = True) -> bool:
        """Delete workspace (soft delete by default)."""
        if soft_delete:
            return self.update_workspace(workspace_id, {'is_active': False})
        else:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute('DELETE FROM workspaces WHERE id = ?', (workspace_id,))
                conn.commit()
                return cursor.rowcount > 0
    
    def test_connection(self, workspace: WorkspaceConfig) -> Dict[str, Union[bool, str]]:
        """Test database connection for a workspace."""
        try:
            if workspace.database_type == DatabaseType.POSTGRESQL:
                import psycopg
                conn_str = workspace.get_connection_string()
                
                with psycopg.connect(conn_str, connect_timeout=5) as conn:
                    with conn.cursor() as cur:
                        cur.execute('SELECT version()')
                        version = cur.fetchone()[0]
                        return {
                            'success': True,
                            'message': f'Connected successfully. {version}',
                            'version': version
                        }
            
            elif workspace.database_type == DatabaseType.ORACLE:
                import oracledb
                config = workspace.connection_config
                
                with oracledb.connect(
                    user=config['username'],
                    password=config['password'],
                    host=config['host'],
                    port=config['port'],
                    service_name=config['service_name']
                ) as conn:
                    with conn.cursor() as cur:
                        cur.execute('SELECT * FROM v$version WHERE ROWNUM = 1')
                        version = cur.fetchone()[0]
                        return {
                            'success': True,
                            'message': f'Connected successfully. {version}',
                            'version': version
                        }
            
            else:
                return {
                    'success': False,
                    'message': f'Unsupported database type: {workspace.database_type}'
                }
        
        except Exception as e:
            return {
                'success': False,
                'message': f'Connection failed: {str(e)}'
            }
    
    def _row_to_workspace(self, row: sqlite3.Row) -> WorkspaceConfig:
        """Convert database row to WorkspaceConfig."""
        return WorkspaceConfig(
            name=row['name'],
            database_type=DatabaseType(row['database_type']),
            connection_config=json.loads(row['connection_config']),
            description=row['description'],
            created_at=row['created_at'],
            updated_at=row['updated_at'],
            is_active=bool(row['is_active'])
        )
    
    def _row_to_dict(self, row: sqlite3.Row) -> Dict:
        """Convert database row to dictionary."""
        return {
            'id': row['id'],
            'name': row['name'],
            'database_type': row['database_type'],
            'connection_config': json.loads(row['connection_config']),
            'description': row['description'],
            'created_at': row['created_at'],
            'updated_at': row['updated_at'],
            'is_active': bool(row['is_active'])
        }


# Convenience functions for common operations
def create_postgresql_workspace(name: str, host: str, port: int, database: str, 
                               username: str, password: str, description: str = None) -> WorkspaceConfig:
    """Create a PostgreSQL workspace configuration."""
    return WorkspaceConfig(
        name=name,
        database_type=DatabaseType.POSTGRESQL,
        connection_config={
            'host': host,
            'port': port,
            'database': database,
            'username': username,
            'password': password
        },
        description=description
    )


def create_oracle_workspace(name: str, host: str, port: int, service_name: str,
                           username: str, password: str, description: str = None) -> WorkspaceConfig:
    """Create an Oracle workspace configuration."""
    return WorkspaceConfig(
        name=name,
        database_type=DatabaseType.ORACLE,
        connection_config={
            'host': host,
            'port': port,
            'service_name': service_name,
            'username': username,
            'password': password
        },
        description=description
    )


# Global workspace manager instance
workspace_manager = WorkspaceManager()
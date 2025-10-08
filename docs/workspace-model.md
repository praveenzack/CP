# Workspace Data Model Documentation

## Overview

The ContextPulse workspace data model provides a flexible architecture for managing multiple database connections (PostgreSQL and Oracle) within a single application. Each workspace represents a configured database environment that users can select and use for analytics.

## Data Model Design

### Core Components

1. **WorkspaceConfig** - Data class representing a workspace configuration
2. **WorkspaceManager** - Service class for CRUD operations and persistence
3. **DatabaseType** - Enum for supported database types
4. **SQLite Storage** - Lightweight persistence layer

### Database Schema

```sql
CREATE TABLE workspaces (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    database_type TEXT NOT NULL,  -- 'postgresql' or 'oracle'
    connection_config TEXT NOT NULL,  -- JSON blob with connection details
    description TEXT,
    created_at TEXT NOT NULL,  -- ISO 8601 timestamp
    updated_at TEXT NOT NULL,  -- ISO 8601 timestamp
    is_active INTEGER DEFAULT 1  -- Soft delete support
);
```

### Storage Decision Rationale

**Chosen: SQLite**
- ✅ Lightweight and embedded (no separate database server)
- ✅ ACID compliance for data integrity
- ✅ Schema evolution support
- ✅ Good performance for workspace management operations
- ✅ Easy backup and migration (single file)

**Alternatives Considered:**

**JSON File Storage:**
- ❌ No atomic operations (risk of corruption)
- ❌ No concurrent access support
- ❌ No query capabilities
- ✅ Simple to implement

**In-Memory Storage:**
- ❌ Data loss on restart
- ❌ No persistence between sessions
- ✅ Fast access
- ✅ Simple for development

### Data Structure

```python
@dataclass
class WorkspaceConfig:
    name: str                    # User-friendly workspace name
    database_type: DatabaseType  # POSTGRESQL or ORACLE
    connection_config: Dict      # Database-specific connection parameters
    description: Optional[str]   # Optional description
    created_at: str             # ISO 8601 timestamp
    updated_at: str             # ISO 8601 timestamp
    is_active: bool             # Soft delete flag
```

### Connection Configuration Formats

**PostgreSQL:**
```json
{
    "host": "localhost",
    "port": 5432,
    "database": "analytics_db",
    "username": "user",
    "password": "password"
}
```

**Oracle:**
```json
{
    "host": "localhost", 
    "port": 1521,
    "service_name": "XEPDB1",
    "username": "system",
    "password": "password"
}
```

## API Operations

### Core CRUD Operations

1. **create_workspace(workspace: WorkspaceConfig) -> int**
   - Creates new workspace with auto-generated ID
   - Returns workspace ID on success

2. **get_workspace(workspace_id: int) -> Optional[WorkspaceConfig]**
   - Retrieves workspace by ID
   - Returns None if not found

3. **get_workspace_by_name(name: str) -> Optional[WorkspaceConfig]**
   - Retrieves workspace by unique name
   - Returns None if not found

4. **list_workspaces(active_only: bool = True) -> List[Dict]**
   - Lists all workspaces
   - Can include soft-deleted workspaces

5. **update_workspace(workspace_id: int, updates: Dict) -> bool**
   - Updates workspace configuration
   - Returns True if successful

6. **delete_workspace(workspace_id: int, soft_delete: bool = True) -> bool**
   - Soft delete (default) or hard delete
   - Returns True if successful

### Utility Operations

1. **test_connection(workspace: WorkspaceConfig) -> Dict[str, Union[bool, str]]**
   - Tests database connectivity
   - Returns success status and message

2. **get_connection_string() -> str**
   - Generates database-specific connection string
   - Used by database clients

## File Structure

```
app/models/
├── __init__.py          # Package initialization, exports
├── workspace.py         # Core workspace model and manager
data/
└── workspaces.db       # SQLite database (auto-created)
```

## Usage Examples

### Creating Workspaces

```python
from app.models.workspace import (
    workspace_manager,
    create_postgresql_workspace,
    create_oracle_workspace
)

# Create PostgreSQL workspace
pg_workspace = create_postgresql_workspace(
    name="Production Analytics",
    host="prod-db.example.com",
    port=5432,
    database="analytics",
    username="analytics_user",
    password="secure_password"
)

workspace_id = workspace_manager.create_workspace(pg_workspace)
```

### Testing Connections

```python
# Test workspace connection
result = workspace_manager.test_connection(pg_workspace)
if result['success']:
    print(f"Connected: {result['message']}")
else:
    print(f"Failed: {result['message']}")
```

### Listing and Selection

```python
# Get all active workspaces
workspaces = workspace_manager.list_workspaces()

# Select workspace by name
workspace = workspace_manager.get_workspace_by_name("Production Analytics")

# Get connection string for database client
if workspace:
    conn_str = workspace.get_connection_string()
```

## Security Considerations

1. **Password Storage**: Currently stored as plaintext in SQLite. Consider encryption for production.
2. **File Permissions**: SQLite file should have restricted permissions (600).
3. **Connection Validation**: Always validate connection parameters before storage.
4. **Audit Trail**: Track workspace configuration changes for security.

## Future Enhancements

1. **Encryption**: Encrypt sensitive connection parameters
2. **Connection Pooling**: Add connection pool management per workspace
3. **Health Monitoring**: Periodic connection health checks
4. **Backup/Export**: Workspace configuration backup and restoration
5. **Authentication Integration**: Integrate with OAuth/LDAP for database credentials
6. **Connection Templates**: Predefined connection templates for common setups

## Dependencies

- **sqlite3**: Built-in Python SQLite support
- **psycopg**: PostgreSQL adapter (binary version recommended)
- **oracledb**: Oracle database adapter
- **dataclasses**: Python dataclass support
- **enum**: Enum type support
- **json**: JSON serialization for connection configs
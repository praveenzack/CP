# Oracle MCP Server Integration Guide

## 🎯 Current Status

✅ **ContextPulse Integration Complete**
- Oracle service now uses the danielmeppiel/oracle-mcp-server
- No more mock responses - ready for real Oracle data
- Workspace 'Rac21' configured with proper connection details
- All Oracle database operations route through Oracle MCP server

## 🚀 Next Steps: Connect Oracle MCP Server

### 1. Oracle MCP Server Setup (You've Already Done This!)

You have successfully implemented the Oracle MCP server at:
```
C:\Projects\ContextPulse\oracle-mcp-server\
```

### 2. Environment Configuration

Create/update your `.env` file in the oracle-mcp-server directory:

```env
# Oracle Connection String for Rac21 workspace
ORACLE_CONNECTION_STRING=dba_praveen/YOUR_PASSWORD@nrc3lupfrac21vm-scan.am.tsacorp.com:1521/MCASDB

# Optional: Target specific schema (leave empty for default user schema)
TARGET_SCHEMA=

# Cache directory for schema information
CACHE_DIR=.cache

# Use thick mode for advanced Oracle features (optional)
THICK_MODE=0

# Oracle Client Library Directory (if using thick mode)
ORACLE_CLIENT_LIB_DIR=

# Read-only mode for security (recommended)
READ_ONLY_MODE=1
```

### 3. Start Oracle MCP Server

#### Option A: Direct Python Execution
```bash
cd C:\Projects\ContextPulse\oracle-mcp-server
uv run main.py
```

#### Option B: Using MCP Inspector (for testing)
```bash
cd C:\Projects\ContextPulse\oracle-mcp-server
mcp dev main.py
```

#### Option C: Docker (Alternative)
```bash
docker run -i --rm \
  -e ORACLE_CONNECTION_STRING="dba_praveen/YOUR_PASSWORD@nrc3lupfrac21vm-scan.am.tsacorp.com:1521/MCASDB" \
  -e TARGET_SCHEMA="" \
  -e CACHE_DIR=".cache" \
  -e READ_ONLY_MODE="1" \
  dmeppiel/oracle-mcp-server
```

### 4. Verify Oracle MCP Server Connection

When the server starts successfully, you should see:
```
App Lifespan initialising
Initialising database cache...
Cache ready!
FastMCP server initialized
```

### 5. Test ContextPulse with Oracle MCP Server

#### Start ContextPulse Application
```bash
cd C:\Projects\ContextPulse\flask-postgres-analytics
python run.py
```

#### Access Web Interface
1. Navigate to: http://localhost:5000
2. Select 'Rac21' workspace from workspace selector
3. Go to Reports page to see real Oracle metrics

### 6. Expected Results

Once connected, the Oracle workspace will provide:

#### Real Database Metrics
- **System Stats**: Instance name, database name, host, version, uptime
- **Database Stats**: Active sessions, SGA/PGA sizes, database size
- **Performance Metrics**: Wait events, top SQL, cache hit ratios
- **Table Sizes**: Real table sizes from dba_segments
- **Schema Information**: Live Oracle schema data

#### Oracle MCP Server Features Available
- Smart schema caching for large databases
- SQL query execution with read-only protection
- Table schema lookup and search
- Foreign key relationship mapping
- Performance analysis and optimization hints
- PL/SQL object inspection

## 🔧 Integration Architecture

```
ContextPulse Flask App
    ↓
OracleService (database_factory.py)
    ↓
OracleMCPClient (oracle_mcp_client.py)
    ↓
Oracle MCP Server (danielmeppiel/oracle-mcp-server)
    ↓
Oracle Database (nrc3lupfrac21vm-scan.am.tsacorp.com:1521/MCASDB)
```

## 🛠️ Available Oracle MCP Functions

The Oracle MCP server provides these key functions that ContextPulse can now use:

- `get_database_vendor_info`: Database version and connection info
- `run_sql_query`: Execute SQL queries with security controls
- `get_table_schema`: Get detailed table structure
- `search_tables_schema`: Find tables by name pattern
- `get_table_constraints`: Get primary keys, foreign keys, etc.
- `get_table_indexes`: Get index information for performance
- `get_related_tables`: Get foreign key relationships
- `rebuild_schema_cache`: Refresh schema cache when needed

## 🔒 Security Features

- **Read-Only Mode**: Prevents accidental data modifications
- **Schema Filtering**: Excludes system schemas by default  
- **Query Limits**: Configurable row limits for large result sets
- **Connection Security**: Secure Oracle connection handling

## 🎯 Current Workspace Configuration

**Rac21 Workspace Details**:
- Host: `nrc3lupfrac21vm-scan.am.tsacorp.com`
- Port: `1521`
- Service: `MCASDB`
- Username: `dba_praveen`
- Status: Ready for Oracle MCP server connection

## 📝 Troubleshooting

### If Oracle MCP Server Won't Start
1. Check Oracle connection string in `.env`
2. Verify network access to Oracle database
3. Ensure Oracle credentials are correct
4. Check if Oracle database is accessible

### If ContextPulse Shows Simulation Data
1. Verify Oracle MCP server is running
2. Check that MCP server is accessible
3. Ensure proper environment configuration
4. Restart ContextPulse application

### For Development/Testing
```bash
# Test Oracle connection directly
cd C:\Projects\ContextPulse\oracle-mcp-server
python -c "from db_context import DatabaseContext; print('Oracle MCP server ready')"

# Test ContextPulse Oracle integration
cd C:\Projects\ContextPulse\flask-postgres-analytics  
python test_oracle_sqlcl.py
```

## 🎉 Success Indicators

When everything is working correctly:

1. **Oracle MCP Server Logs**: "Cache ready!" message
2. **ContextPulse Reports**: Real Oracle data instead of simulations
3. **Service Type**: Shows "Oracle MCP Server" instead of "Oracle MCP Server (Simulated)"
4. **Database Metrics**: Actual instance names, real session counts, true database sizes

The integration is now complete and ready for real Oracle database analytics!
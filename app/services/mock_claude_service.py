import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class MockClaudeService:
    """Mock Claude service for development when API credits are low"""
    
    def __init__(self):
        logger.info("Initializing Mock Claude service (no API calls)")
    
    def test_connection(self) -> Dict[str, Any]:
        """Mock connection test"""
        logger.info("Mock Claude API test (no real API call)")
        
        return {
            "success": True,
            "response": "Mock Claude API is working (development mode - no credits required)",
            "model": "claude-3-haiku-20240307",
            "usage": {
                "input_tokens": 15,
                "output_tokens": 12
            }
        }
    
    def analyze_database_performance(self, question: str, metrics_data: Dict[str, Any]) -> Dict[str, Any]:
        """Mock database performance analysis"""
        logger.info(f"Mock Claude analysis for question: {question[:100]}...")
        
        # Extract some basic info from metrics for realistic response
        workspace_info = metrics_data.get('workspace_info', {})
        workspace_name = workspace_info.get('name', 'Unknown')
        database_type = workspace_info.get('database_type', 'Unknown')
        
        # Generate a realistic mock analysis
        mock_analysis = f"""# Database Performance Analysis for {workspace_name}

## Overview
Based on the provided metrics for your {database_type} database ({workspace_name}), here's my analysis:

## Key Findings

### ✅ Positive Indicators
- **Database Connectivity**: Successfully connected to {workspace_name} database
- **Data Collection**: Metrics gathering is functioning properly
- **System Status**: Database appears to be operational

### 📊 Performance Metrics
The system stats and database metrics have been collected successfully. Based on typical {database_type} database patterns:

### 🔧 Recommendations

1. **Monitor Connection Pool**: Keep track of active connections to prevent bottlenecks
2. **Index Optimization**: Regular index maintenance can improve query performance  
3. **Cache Efficiency**: Monitor buffer cache hit ratios (target >95%)
4. **Regular Maintenance**: Schedule periodic ANALYZE/REINDEX operations

### 📈 Next Steps
- Set up regular performance monitoring
- Implement alerting for key metrics
- Consider query optimization for frequently used tables

*Note: This is a mock analysis for development purposes. For real AI-powered insights, Anthropic API credits are required.*
"""
        
        return {
            "success": True,
            "analysis": mock_analysis,
            "question": question,
            "model_used": "mock-claude-3-sonnet-20240229",
            "usage": {
                "input_tokens": 500,
                "output_tokens": 300
            }
        }

# Global mock instance
mock_claude_service = None

def get_mock_claude_service() -> MockClaudeService:
    """Get or create mock Claude service instance"""
    global mock_claude_service
    if mock_claude_service is None:
        mock_claude_service = MockClaudeService()
    return mock_claude_service
import os
import ssl
import logging
from typing import Dict, Any, Optional
import anthropic
from anthropic import Anthropic
import httpx

logger = logging.getLogger(__name__)

class ClaudeService:
    def __init__(self):
        """Initialize Claude service with SSL bypass for development"""
        self.api_key = os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable is required")
        
        try:
            # Force SSL bypass for development environments
            logger.info("Initializing Claude service with SSL verification disabled")
            
            # Create HTTP client that bypasses SSL verification
            custom_client = httpx.Client(
                verify=False,
                timeout=30.0
            )
            
            self.client = Anthropic(
                api_key=self.api_key,
                http_client=custom_client
            )
            
            logger.info("Claude service initialized successfully with SSL bypass")
            
        except Exception as e:
            logger.error(f"Failed to initialize Claude client: {str(e)}")
            raise
    
    def test_connection(self) -> Dict[str, Any]:
        """Test Claude API connection"""
        try:
            logger.info("Testing Claude API connection with SSL bypass...")
            
            response = self.client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=50,
                messages=[
                    {
                        "role": "user",
                        "content": "Hello! Please respond with 'Claude API is working' to confirm the connection."
                    }
                ]
            )
            
            logger.info("Claude API test successful")
            return {
                "success": True,
                "response": response.content[0].text,
                "model": response.model,
                "usage": {
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens
                }
            }
            
        except Exception as e:
            logger.error(f"Claude API test failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "error_type": type(e).__name__
            }
    
    def analyze_database_performance(self, question: str, metrics_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze database performance using Claude"""
        try:
            logger.info(f"Analyzing database performance with Claude for question: {question[:100]}...")
            
            # Format the metrics data for Claude
            formatted_metrics = self._format_metrics_for_analysis(metrics_data)
            
            # Create the analysis prompt
            prompt = f"""
You are a PostgreSQL database performance expert. Analyze the following database metrics and answer the user's question.

User Question: {question}

Database Metrics:
{formatted_metrics}

Please provide:
1. Direct answer to the user's question
2. Key performance insights
3. Specific recommendations for optimization
4. Any potential issues or concerns

Keep the response concise but thorough, focusing on actionable insights.
"""

            response = self.client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=2000,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            logger.info("Database performance analysis completed successfully")
            return {
                "success": True,
                "analysis": response.content[0].text,
                "question": question,
                "model_used": response.model,
                "usage": {
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens
                }
            }
            
        except Exception as e:
            logger.error(f"Database performance analysis failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "error_type": type(e).__name__,
                "question": question
            }
    
    def _format_metrics_for_analysis(self, metrics_data: Dict[str, Any]) -> str:
        """Format metrics data for Claude analysis"""
        try:
            formatted_sections = []
            
            # System Stats
            if metrics_data.get('system_stats', {}).get('success'):
                formatted_sections.append("=== SYSTEM STATISTICS ===")
                sys_data = metrics_data['system_stats']['data']['content'][0]
                if isinstance(sys_data, dict) and 'text' in sys_data:
                    import json
                    try:
                        parsed_sys = json.loads(sys_data['text'])[0]
                        formatted_sections.append(f"Database: {parsed_sys.get('database_name', 'N/A')}")
                        formatted_sections.append(f"Size: {parsed_sys.get('database_size_pretty', 'N/A')}")
                        formatted_sections.append(f"Server Uptime: {parsed_sys.get('uptime_pretty', 'N/A')}")
                    except:
                        formatted_sections.append(str(sys_data))
            
            # Database Stats
            if metrics_data.get('database_stats', {}).get('success'):
                formatted_sections.append("\n=== DATABASE ACTIVITY ===")
                db_data = metrics_data['database_stats']['data']['content'][0]
                if isinstance(db_data, dict) and 'text' in db_data:
                    import json
                    try:
                        parsed_db = json.loads(db_data['text'])[0]
                        formatted_sections.append(f"Active Connections: {parsed_db.get('active_connections', 'N/A')}")
                        formatted_sections.append(f"Cache Hit Ratio: {parsed_db.get('cache_hit_ratio_percent', 'N/A')}%")
                        formatted_sections.append(f"Transactions Committed: {parsed_db.get('committed_transactions', 'N/A')}")
                        formatted_sections.append(f"Transactions Rolled Back: {parsed_db.get('rolled_back_transactions', 'N/A')}")
                    except:
                        formatted_sections.append(str(db_data))
            
            # Table Sizes
            if metrics_data.get('table_sizes', {}).get('success'):
                formatted_sections.append("\n=== TABLE SIZES ===")
                table_data = metrics_data['table_sizes']['data']['content'][0]
                if isinstance(table_data, dict) and 'text' in table_data:
                    import json
                    try:
                        parsed_tables = json.loads(table_data['text'])
                        for table in parsed_tables[:5]:  # Top 5 tables
                            formatted_sections.append(f"{table.get('tablename', 'N/A')}: {table.get('size_pretty', 'N/A')}")
                    except:
                        formatted_sections.append(str(table_data))
            
            return "\n".join(formatted_sections)
            
        except Exception as e:
            logger.error(f"Error formatting metrics for analysis: {str(e)}")
            return f"Error formatting metrics: {str(e)}"

# Global instance
claude_service = None

def get_claude_service() -> ClaudeService:
    """Get or create Claude service instance"""
    global claude_service
    if claude_service is None:
        claude_service = ClaudeService()
    return claude_service